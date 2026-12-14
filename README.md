# Miele Data Act for Home Assistant

**English** | [Deutsch](README.de.md)

Read-only custom integration for [Home Assistant](https://www.home-assistant.io/) that uses the official **[Miele Data Act API](https://developer.miele.com)**. Under the EU Data Act, Miele gives owners access to the data their appliances send to the Miele cloud, including values that the regular Miele 3rd Party API (and the core `miele` integration) does not provide.

The main reason for this integration: the **hygiene counter of Miele washing machines**, the number of washes below 60 °C since the last hot wash or machine cleaning. The machine shows the hygiene assistant once the counter reaches its limit; until now Home Assistant could only guess the value.

## What it does

- **Hygiene counter** and **hygiene limit** of washing machines
- **Operating hours**, **energy total** (kWh) and **water total** (l) as counters for the energy dashboard and long-term statistics
- Only values the appliance actually reports become entities
- One device per appliance, English and German entity names
- Polling every 15 minutes, **read only**: no control, no writes

| Sensor | Data Act value |
|---|---|
| Hygiene counter | `19903` LC_HYGIENECOUNTER (cumulated) |
| Hygiene limit | `19904` (current, diagnostic) |
| Operating hours | `19` (cumulated) |
| Energy total | `1` (Wh, shown in kWh) |
| Water total | `2` (ml, shown in l) |
| Energy last run | `3` (Wh, shown in kWh): consumption of the last finished run; Miele updates it with a delay of up to a few hours |
| Water last run | `4` (ml, shown in l) |
| Value 6, Value 28 | `6` (current), `28` (cumulated): meaning unknown, diagnostic, hidden by default (still recorded) |

## Requirements

- A Miele appliance connected to the Miele app (Wi-Fi)
- A personal client for the Miele Data Act API: register at [developer.miele.com](https://developer.miele.com) → *Get involved*. You get a client ID and a client secret by mail. Activation can take up to an hour; before that the login answers "client not found".
- Redirect URI of the client: `https://my.home-assistant.io/redirect/oauth`

## Installation

[![Open in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=textlastig&repository=miele_ha&category=Integration)

1. HACS → *Custom repositories* → `textlastig/miele_ha`, type *Integration*, then download *Miele Data Act*.
2. Restart Home Assistant.

Manual: copy `custom_components/miele_dataact` to `config/custom_components/` and restart.

## Setup

1. *Settings → Devices & services → Add integration → Miele Data Act*.
2. Enter the client ID and the client secret (stored as Application Credentials).
3. Log in with the Miele account the appliance belongs to, select the appliances and confirm the consent.

When the login expires, Home Assistant asks for a new login (re-authentication).

## Limits

- Cloud only: no values while the appliance or the Miele cloud is offline.
- The API returns statistics, not live states; use the core `miele` integration or Miele@LAN for status and programs.
- `LatestOperationRuns` and `ConsumptionStatistics` returned no data for a WK720i so far and are not used.
- Tested with a Miele WK720i (generation W2_T2).

## License

MIT. Not affiliated with or endorsed by Miele & Cie. KG.
