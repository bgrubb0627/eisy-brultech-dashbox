# BrultechDashbox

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
