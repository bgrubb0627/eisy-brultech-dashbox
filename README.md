# BrultechDashbox

Reads every channel from a Brultech Dashbox (GEM energy monitor) over HTTP and shows each one as its own node on the eisy.

## How it works
The plugin polls the Dashbox web server's live-data endpoint (`http://<ip>:<port>/index.php/pages/search/getLive/`) on a timer you control. This endpoint is undocumented by Brultech; the JSON shape (`chanGraph` list with `ch_name`, `value`, `kwh`, `ctype`) was verified against a real Dashbox, but it could change with firmware updates.

## Configuration
- `ip_address` - Dashbox IP (e.g. 192.168.1.150)
- `port` - Dashbox web server port (normally 80)
- `update_interval` - seconds between reads (default 15, minimum 5)

## Nodes
- **Power channel** (ctype 0 and 4): power in W (negative = generation) and today's kWh.
- **Voltage** (ctype 3): volts.
- **Sensor** (other ctypes: temperature, solar, wind...): raw value and channel type; units are not documented by the Dashbox, so none are assumed.

Nodes are identified by a hash of the channel name, so they stay stable when the Dashbox reorders channels by wattage. Renaming a channel on the Dashbox creates a new node.

## Images
Each node has an `Image` property (set / not set) whose display text is the image URL or uploaded file name. Assign images either in the "Channel images" list on the configuration page (channel name + http/https URL) or by uploading a file named after the channel (e.g. `Pool Pump.jpg`) in the plugin's File Manager. IoX nodes only carry values and text, so the eisy UI / UD Mobile are not known to render the picture itself.

## Compatibility and known limitations
- **Undocumented API.** Brultech does not document the `getLive` endpoint. This plugin was written against the JSON returned by one Dashbox (32 channels) and has not been tested on other units or firmware versions. If your Dashbox returns different fields, channels may be missing or show raw values. Please report what you see.
- **Units.** Only power (W, kWh) and voltage (V) channels are given units. Other channel types report the raw value with no assumed unit.
- **Channel renames.** Nodes are keyed on the channel name, so renaming a channel on the Dashbox creates a new node and leaves the old one behind.
- **Testing status.** Tested by the author on a single eisy. It has not yet been installed on a second eisy.

## Troubleshooting
- **Plugin stays at "starting".** On the author's eisy this was caused by an outdated `udi_interface` (3.3.14) in the `admin` account's user-level Python packages, which has no matching MQTT certificate for the plugin. This plugin requires `udi_interface>=3.4.7`. If you see the same symptom, check the installed version and upgrade it as the `admin` user:

      python3 -m pip show udi_interface
      python3 -m pip install --user --upgrade "udi_interface>=3.4.7"

  Then restart the plugin. This fixed it on the author's eisy; it has not been confirmed on others.
- **"not found in database" warnings on the first poll.** Seen briefly right after nodes are created; expected. If they continue on later polls, please report it.
- **No data.** Confirm the Dashbox is reachable from the eisy and that `http://<ip>:<port>/index.php/pages/search/getLive/` returns JSON in a browser.

## License Notice

This plugin's development referenced the following source(s), whose license is not on the standard permissive allowlist. Review their license terms before relying on or redistributing this plugin:

- [GitHub - taz-man/eisy-occupancy-webhook · GitHub](https://github.com/taz-man/eisy-occupancy-webhook) -- license: NOASSERTION

See LICENSE.md for full third-party attribution.
