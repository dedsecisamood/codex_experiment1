# Delta Wing Ground Control Interface

Production-oriented custom Ground Control Interface for a high-speed delta-wing EDF UAV using Pixhawk-class MAVLink telemetry.

The repository contains:

- Electron + React + TypeScript desktop interface.
- Python telemetry backend with MAVLink adapter, simulator mode, safety monitor, mission validator, logging, and a stdlib WebSocket bridge.
- Shared TypeScript interfaces and JSON schemas.
- Field operation and architecture docs.
- Backend unit tests that run without external hardware.

## Quick Start

Backend simulator:

```powershell
& "C:\Users\SiamA\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" services/telemetry/server.py --endpoint sim
```

Desktop app:

```powershell
npm install
npm run dev
```

Browser demo mode:

```powershell
npm.cmd run dev:web
```

The backend defaults to `ws://127.0.0.1:8765/telemetry` and emits simulated telemetry when no MAVLink endpoint is provided.

## MAVLink Endpoint Examples

```powershell
python services/telemetry/server.py --endpoint udp:127.0.0.1:14550
python services/telemetry/server.py --endpoint tcp:127.0.0.1:5760
python services/telemetry/server.py --endpoint COM6 --baud 57600
```

Install optional hardware dependencies before connecting to a real vehicle:

```powershell
pip install -r requirements.txt
```

## Safety Notes

This GCI is designed for lawful research and training operations. Payload controls are implemented as guarded research-payload events by default and do not map to an actuator channel unless a responsible integrator adds and verifies that hardware-specific mapping.

Before field testing, run SITL, bench-test every command path, verify failsafe thresholds, and follow `docs/safety-checklist.md`.
