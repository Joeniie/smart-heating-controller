# Smart Heating Controller

A small Home Assistant custom integration that follows a recommended heating-source sensor and controls either a pellet stove or an air conditioner during a configurable daily time window.

## Features

- Select the recommended-source sensor and the two climate entities in the UI.
- Configure a daily start time, end time, and target temperature.
- Recognizes `Pelletkachel` and `Air Conditioning` (also common `Airco` / `Pellet stove` variants).
- Turns the non-selected climate entity off before requesting heat from the selected one.
- Turns both climate entities off outside the configured time window.
- Re-evaluates after Home Assistant starts, after relevant entity changes, and once per minute for time-window boundaries.
- Optional pellet-stove status sensor safety interlock: the air conditioner will not be started until that sensor reports `OFF`. If no status sensor is configured, the integration requires the pellet climate entity itself to report `off` before starting the air conditioner.
- Unknown or unavailable recommended-source values do not trigger a new heating command.

## Install with HACS

1. In HACS, open **Integrations**.
2. Open the menu and choose **Custom repositories**.
3. Add `https://github.com/Joeniie/smart-heating-controller` with category **Integration**.
4. Install **Smart Heating Controller** and restart Home Assistant.
5. Go to **Settings → Devices & services → Add integration** and select **Smart Heating Controller**.
6. Select the recommended-source sensor, pellet-stove climate entity, air-conditioner climate entity, and (optionally) the pellet-stove status sensor. Set the time window and target temperature.

## How it works

The integration does not calculate energy prices or choose the preferred heat source. It follows the state of the selected source sensor. The expected values are `Pelletkachel` and `Air Conditioning`. It only applies a selected source while the configured time window is active.

The time window is a daily local-time window. Overnight windows are supported (for example 17:00 to 06:00). Equal start and end times are treated as an always-active window.

When switching from the pellet stove to the air conditioner, the integration first requests the pellet stove to turn off. It then waits for the configured pellet status sensor to report `OFF`, or, if none is configured, for the pellet climate entity to report `off`. This is a conservative interlock; it does not replace commissioning or the manufacturer's safety procedures. Configure the status sensor only if it reliably reports the stove's actual shutdown state.

## Entities used in this installation

Suggested initial selections for one installation:

- Recommended source: `sensor.meterkast_smart_house_heating_pellet_recommended_source`
- Pellet stove: `climate.pelletkachel`
- Living-room air conditioner: `climate.air_conditioning_huiskamer`

Entity IDs are selected in the setup UI and are not hard-coded.

## Development

Run tests with `pytest`. The pure source-normalization and time-window logic is covered by unit tests.

## License

MIT. See [LICENSE](LICENSE).
