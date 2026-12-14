# Miele Data Act for Home Assistant

Read-only Home Assistant integration for the official **Miele Data Act API**
(<https://developer.miele.com>, EU Data Act). It shows values the Miele 3rd Party
API (and the core `miele` integration) does not provide, for example the
**hygiene counter of a washing machine** (number of washes below 60 °C since the
last hot wash / machine cleaning).

## Sensors

Created only if the appliance reports the value:

| Sensor | Data Act value |
|---|---|
| Hygiene counter | `19903` (LC_HYGIENECOUNTER, cumulated) |
| Hygiene limit | `19904` (current, diagnostic) |
| Operating hours | `19` (cumulated) |
| Energy total | `1` (Wh, shown in kWh) |
| Water total | `2` (ml, shown in l) |

Polling every 15 minutes (`GET /Appliances/Wifi`, `GET /Appliances/{id}/Statistics`).
No control, no writes.

## Setup

1. Register at developer.miele.com → *Get involved* (personal, non-commercial).
   Activation can take up to an hour.
2. Install via HACS (custom repository) and restart Home Assistant.
3. *Settings → Devices & services → Add integration → Miele Data Act*, enter the
   client ID and secret, log in with the Miele account and select the appliances.

Tested with a Miele WK720i (generation W2_T2).
