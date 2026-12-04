# N4DSC08 RTU over TCP for Home Assistant

Custom integration for the eight-channel N4DSC08 DS18B20 module through a **transparent TCP to RS485 gateway**. Communication uses Modbus **RTU frames with CRC over TCP**, not Modbus TCP (MBAP).

1. In Home Assistant open HACS > menu > Custom repositories; paste your public repository URL, select **Integration**, add and install.
2. Restart Home Assistant. Open Settings > Devices & services > Add integration > **N4DSC08 RTU over TCP**.

Example repository layout:

```text
ha-n4dsc08/
  hacs.json
  README.md
  custom_components/
    n4dsc08/
      __init__.py
      manifest.json
      config_flow.py
      modbus.py
      const.py
      entity.py
      sensor.py
      number.py
      select.py
      strings.json
      brand/icon.png
      translations/pl.json
      translations/en.json
```

## Configuration

- Gateway host/IP: your TCP to RS485 converter address
- TCP port: the converter's **transparent serial TCP** port (default shown as 502, but depends on converter)
- Slave ID: 1 by default
- RS485 serial settings on converter: 9600 baud, 8N1 (device factory defaults)
- Device automatic reporting must be disabled: register 245 = 0, or unsolicited RTU frames may disrupt polling.
- The UI checks communication by reading register 160 on setup. Options allow polling every 5 to 3600 seconds.

## Entities

- 8 temperature sensors, FC03 holding registers 160-167; signed 16-bit / 10 degrees Celsius, error 0x8000 marks entity unavailable.
- 8 raw signed correction register numbers, FC03/FC06 addresses 192-199. **The manual does not specify a correction scale**, so these are deliberately presented as raw register values. Verify the scaling before adjusting.
- Sensor probe mode select: register 243, values 0 or 1.
- Anomaly threshold raw number: register 244, values 0-255. The manual's example for 255 is inconsistent with 0.1-degree steps, so treat it as a raw setting.

All write entities are configuration entities. Changing them writes to physical hardware. The integration does **not** expose address, baud rate, factory reset or automatic reporting as write entities.

## Troubleshooting

- No entities? Confirm transparent RTU-over-TCP mode, not Modbus TCP gateway mode; inspect TCP port, RS485 polarity, device slave ID, baud/parity.
- Values unavailable? `0x8000` indicates sensor fault; check sensor wiring.
- Avoid two Modbus masters sharing the same gateway/session.
- If your converter uses Modbus TCP/MBAP, this integration is not compatible with that mode.

## Compatibility and status

Requires Home Assistant with custom integration support and `pymodbus==3.13.1`. Source syntax and packaging were checked, but **no live Home Assistant or hardware end-to-end test has been performed**. Treat version 1.0.2 as an initial test release.

Visual in this file was generated with Microsoft Copilot.

## v1.0.1: configuration form loading hotfix

Imports of PyModbus are now delayed until the connection test, rather than during config-flow initialization. This prevents a missing or incompatible PyModbus package from crashing the configuration form itself. It does **not** guarantee that the installed PyModbus version works with the gateway. If the form still fails, inspect the full Home Assistant Core logs for a Python traceback.

## Version 1.0.2 (HAOS 2026.12.0)

Fixes dependency resolution conflict reported by HA Core: `pymodbus==3.11.4` versus `pymodbus==3.13.1`. Uses `pymodbus==3.13.1` matching the installed Home Assistant requirement. Configuration flow loads without importing PyModbus until connection testing. If the Modbus gateway is unreachable, setup is retried. This release has passed static checks but has **not** been tested on the user's HAOS installation or hardware.

### Updating HACS

Upload the contents of this ZIP to the root of the `mickosinski/ha-n4dsc08` GitHub repository, replacing the previous files. In HACS, redownload the integration (use redownload if a new release is not detected), restart Home Assistant, and verify `custom_components/n4dsc08/manifest.json` reports `1.0.2`. Then retry Add integration.
