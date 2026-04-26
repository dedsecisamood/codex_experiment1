from __future__ import annotations

import argparse
import asyncio
import sys
from pathlib import Path
from typing import Any

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from services.telemetry.command_sender import CommandSender
    from services.telemetry.communication_manager import MavlinkTelemetrySource
    from services.telemetry.logger import FlightLogger
    from services.telemetry.mission_engine import MissionEngine
    from services.telemetry.safety_monitor import SafetyMonitor
    from services.telemetry.simulator import SimulatorTelemetrySource
    from services.telemetry.websocket_server import WebSocketHub
else:
    from .command_sender import CommandSender
    from .communication_manager import MavlinkTelemetrySource
    from .logger import FlightLogger
    from .mission_engine import MissionEngine
    from .safety_monitor import SafetyMonitor
    from .simulator import SimulatorTelemetrySource
    from .websocket_server import WebSocketHub


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Delta Wing GCI telemetry backend.")
    parser.add_argument("--endpoint", default="sim", help="MAVLink endpoint or 'sim'.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--baud", type=int, default=57600)
    parser.add_argument("--rate-hz", type=float, default=10.0)
    parser.add_argument("--log-dir", default="data/logs")
    return parser.parse_args()


async def run_backend(args: argparse.Namespace) -> None:
    safety = SafetyMonitor()
    mission_engine = MissionEngine()
    logger = FlightLogger(args.log_dir)
    latest_state: dict[str, Any] = {}

    if args.endpoint == "sim":
        source: Any = SimulatorTelemetrySource(rate_hz=args.rate_hz)
        mavlink_master = None
    else:
        source = MavlinkTelemetrySource(args.endpoint, baud=args.baud, rate_hz=args.rate_hz)
        mavlink_master = source.master

    sender = CommandSender(mission_engine=mission_engine, mavlink_master=mavlink_master)

    async def handle_message(message: dict[str, Any]) -> dict[str, Any]:
        command = str(message.get("command") or message.get("type") or "")
        payload = dict(message.get("payload") or {})
        sender.mavlink_master = getattr(source, "master", None)
        if command == "exportLog":
            fmt = payload.get("format", "json")
            path = logger.export_csv() if fmt == "csv" else logger.export_json()
            result = {
                "type": "commandAck",
                "accepted": True,
                "command": command,
                "message": f"Exported log to {path}",
                "path": str(path),
            }
        else:
            result = sender.handle(command, payload, latest_state)
        logger.command(command, result)
        return result

    hub = WebSocketHub(on_message=handle_message)

    async def telemetry_task() -> None:
        nonlocal latest_state
        async for state in source.stream():
            state["alerts"] = safety.evaluate(state)
            latest_state = state
            logger.telemetry(state)
            await hub.broadcast_json({"type": "telemetry", "state": state})

    await asyncio.gather(hub.run(args.host, args.port), telemetry_task())


def main() -> None:
    args = parse_args()
    try:
        asyncio.run(run_backend(args))
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
