import udi_interface


class SensorNode(udi_interface.Node):
    id = 'bt_sensor'
    drivers = [
        {'driver': 'ST', 'value': 0, 'uom': 56},
        {'driver': 'CTYPE', 'value': 0, 'uom': 56},
        {'driver': 'IMAGE', 'value': 0, 'uom': 25},
    ]

    def update(self, ch, image=None, force=False):
        if ch.get('value') is not None:
            self.setDriver('ST', round(ch['value'], 3), force=force)
        try:
            self.setDriver('CTYPE', int(ch.get('ctype')), force=force)
        except (TypeError, ValueError):
            pass
        img_force = force or getattr(self, '_last_image', None) != image
        self._last_image = image
        self.setDriver('IMAGE', 1 if image else 0, force=img_force, text=image or 'No image')
