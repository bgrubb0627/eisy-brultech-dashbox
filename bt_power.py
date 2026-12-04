import hashlib
import json
import re

import udi_interface

LIVE_PATH = '/index.php/pages/search/getLive/'
IMAGE_EXTENSIONS = ('.jpg', '.jpeg', '.png', '.gif', '.webp', '.bmp', '.svg')


def live_url(ip, port=80):
    """URL of the Dashbox live-data endpoint."""
    return 'http://%s:%d%s' % (str(ip).strip(), int(port), LIVE_PATH)


def norm_name(name):
    """Lower-case, whitespace-collapsed form used for matching and addresses."""
    return re.sub(r'\s+', ' ', str(name or '')).strip().lower()


def strip_prefix(name):
    """Normalised name without the leading channel number ('4 Pool Pump' -> 'pool pump')."""
    return re.sub(r'^\d+\s+', '', norm_name(name))


def node_type(ctype):
    """Map a Dashbox ctype to a nodedef id."""
    ctype = str(ctype)
    if ctype == '3':
        return 'bt_voltage'
    if ctype in ('0', '4'):
        return 'bt_power'
    return 'bt_sensor'


def _num(value):
    try:
        num = float(value)
    except (TypeError, ValueError):
        return None
    if num != num or num in (float('inf'), float('-inf')):
        return None
    return num


def parse_live(payload):
    """Parse the getLive response (bytes, str or dict) into a list of channel dicts.

    Each dict has name, value, kwh, ctype, colour and a stable 'address' derived
    from a hash of the channel name (channel numbers are not unique on a Dashbox).
    Raises ValueError if the response has no 'chanGraph' list.
    """
    if isinstance(payload, (bytes, bytearray)):
        payload = payload.decode('utf-8', 'replace')
    if isinstance(payload, str):
        payload = json.loads(payload)
    if not isinstance(payload, dict) or not isinstance(payload.get('chanGraph'), list):
        raise ValueError("response does not contain a 'chanGraph' list")
    out = []
    seen = {}
    for entry in payload['chanGraph']:
        if not isinstance(entry, dict):
            continue
        name = re.sub(r'\s+', ' ', str(entry.get('ch_name') or '')).strip()
        if not name:
            continue
        key = norm_name(name)
        seen[key] = seen.get(key, 0) + 1
        seed = key if seen[key] == 1 else '%s#%d' % (key, seen[key])
        out.append({
            'name': name,
            'value': _num(entry.get('value')),
            'kwh': _num(entry.get('kwh')),
            'ctype': str(entry.get('ctype', '')),
            'colour': str(entry.get('colour', '')),
            'address': 'bt' + hashlib.md5(seed.encode('utf-8')).hexdigest()[:10],
        })
    return out


def match_image(name, urls, files):
    """Return the image reference for a channel, or None.

    urls: {norm_name(channel): url}; files: {norm_name(file stem): file name}.
    A channel matches with or without its leading number. URLs win over files.
    """
    keys = (norm_name(name), strip_prefix(name))
    for key in keys:
        if key in urls:
            return urls[key]
    for key in keys:
        if key in files:
            return 'file: ' + files[key]
    return None


class PowerNode(udi_interface.Node):
    id = 'bt_power'
    drivers = [
        {'driver': 'ST', 'value': 0, 'uom': 73},
        {'driver': 'KWH_TODAY', 'value': 0, 'uom': 33},
        {'driver': 'IMAGE', 'value': 0, 'uom': 25},
    ]

    def update(self, ch, image=None, force=False):
        if ch.get('value') is not None:
            self.setDriver('ST', round(ch['value']), force=force)
        if ch.get('kwh') is not None:
            self.setDriver('KWH_TODAY', round(ch['kwh'], 3), force=force)
        img_force = force or getattr(self, '_last_image', None) != image
        self._last_image = image
        self.setDriver('IMAGE', 1 if image else 0, force=img_force, text=image or 'No image')
