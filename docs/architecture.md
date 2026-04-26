# Delta Wing GCI Architecture

## Runtime Topology

```text
Pixhawk / MAVLink endpoint
  -> Python telemetry backend
  -> safety monitor, mission engine, logger
  -> local WebSocket bridge
  -> Electron renderer
```

The backend owns telemetry ingestion and command validation. The renderer displays state and requests operator actions, but it does not directly talk to the flight controller.

## Backend Responsibilities

- Maintain MAVLink heartbeat and connection state.
- Normalize MAVLink messages into one `AircraftState`.
- Evaluate safety thresholds every telemetry cycle.
- Validate mission plans before upload.
- Record telemetry, commands, and safety events to JSONL.
- Expose a WebSocket stream at `/telemetry`.

## Frontend Responsibilities

- Render critical state with low-latency visual updates.
- Keep emergency controls visible from the flight screen.
- Provide map-based waypoint editing using offline tiles.
- Display command acknowledgements and vehicle status messages.
- Avoid command execution without backend acknowledgement.

## Command Boundary

All operator commands must cross the backend command validator. The default scaffold supports safe acknowledgements and core mode commands. Research payload controls are guarded and logged, but actuator mapping is intentionally not enabled by default.

