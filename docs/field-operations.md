# Field Operations

## Preflight

1. Start backend in simulator mode and verify the UI updates.
2. Start backend against SITL and verify mode changes, mission upload, RTL, and logging.
3. Connect Pixhawk by USB or telemetry radio.
4. Confirm heartbeat, GPS fix, battery state, and RC link.
5. Confirm all warnings are understood before arming.
6. Load offline map tiles for the test field.
7. Run a mission dry run without propulsion enabled when possible.

## Flight

- Keep the safety console and top status bar visible.
- Treat stale telemetry as unknown aircraft state.
- Prefer hold or RTL before using any destructive emergency action.
- Do not modify mission waypoints during critical recovery unless the team has assigned a dedicated operator.

## Postflight

- Export JSON and CSV logs.
- Review command acknowledgements, alerts, battery trend, GPS health, and link quality.
- Archive the mission file used for the flight.

