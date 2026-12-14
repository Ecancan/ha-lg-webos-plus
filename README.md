# LG webOS TV Plus for Home Assistant

[![HACS Custom](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://hacs.xyz/docs/faq/custom_repositories)
[![Validate](https://github.com/Ecancan/ha-lg-webos-plus/actions/workflows/validate.yml/badge.svg)](https://github.com/Ecancan/ha-lg-webos-plus/actions/workflows/validate.yml)

A custom integration for LG webOS TVs with **built-in power on/off**. You don't need a separate
Wake-on-LAN automation: the integration turns the TV on itself.

It is a fork of [loryanstrant/HA-LG-webOSTV](https://github.com/loryanstrant/HA-LG-webOSTV)
(v0.2.3, MIT), which is itself based on the Home Assistant core `webostv` integration. It uses its own
domain (`webostv_plus`), so it can be installed next to the core integration or `webostv_classic`.

## What's added

| Feature | Details |
|---|---|
| **Power on with Wake-on-LAN** | `media_player.turn_on` sends a magic packet (3× to the broadcast address and the TV's IP). Existing "Device is requested to turn on" device triggers still run. |
| **Power switch** | A `switch.<tv>_power` entity: on = Wake-on-LAN, off = webOS power off. Its state follows the TV screen. |
| **MAC auto-detection** | The wired and Wi-Fi MACs are read from the TV during pairing or at startup while the TV is on. You can also enter them by hand in the options. |
| **No `setup_error` when the TV is off** | `aiowebostv`'s `WebOsTvConnectionError` (e.g. `CLOSE 1008`) is handled, so the entry still loads if HA starts while the TV is off. |
| **`webostv_plus.get_tv_details`** | A response-only service that reads screen state, sound output, foreground app, picture mode and HDMI inputs without changing the TV. |
| **Translations** | English and Turkish. |

The classic behaviour is kept: when the TV can't be reached it shows as `off`, not `unavailable`.

## Installation

### HACS (custom repository)
1. HACS → ⋮ → **Custom repositories** → add `https://github.com/Ecancan/ha-lg-webos-plus`, category **Integration**.
2. Install **LG webOS TV Plus**, then restart Home Assistant.
3. **Settings → Devices & services → Add integration → LG webOS TV Plus**, enter the TV's IP and accept the pairing prompt on the TV.

### Manual
Copy `custom_components/webostv_plus` into `<config>/custom_components/` and restart.

## TV requirements for power on
- Turn on **Settings → General → Devices → TV Management → Quick Start+** (on some models it's **Always Ready**).
- Turn on **Turn on via Wi-Fi / Mobile TV On** (the name depends on the model).
- Give the TV a fixed IP with a DHCP reservation.

## Options
**Settings → Devices & services → LG webOS TV Plus → Configure**
- **Sources**: which inputs and apps appear in the source list. This can only be edited while the TV is on.
- **MAC address(es)**: one or more, separated by commas (e.g. `AA:BB:CC:DD:EE:FF, 11:22:33:44:55:66`).
- **Broadcast address**: the default is `255.255.255.255`. On networks that aren't /24, enter the subnet's own
  broadcast (for example `192.168.71.255` for `192.168.68.0/22`).

## Example
```yaml
action: switch.turn_on
target:
  entity_id: switch.living_room_tv_power
```
```yaml
action: webostv_plus.get_tv_details
target:
  entity_id: media_player.living_room_tv
response_variable: tv
```

## Migrating from `webostv_classic`
This integration uses a different domain, so the two can run side by side. Add the TV under
LG webOS TV Plus, move your automations to the new entities, then remove the old integration. If you
used a Wake-on-LAN automation for `webostv_classic.turn_on`, you can delete it.

## License
MIT. See [LICENSE](LICENSE). Original work © Loryan Strant.
