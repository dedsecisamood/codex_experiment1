from __future__ import annotations

import asyncio
from typing import AsyncIterator, Any

from .mavlink_parser import parse_mavlink_message
from .models import compact_event, default_aircraft_state, now_ms

try:
    from pymavlink import mavutil
except Exception:  # pragma: no cover - optional hardware dependency
    mavutil = None


class MavlinkTelemetrySource:
    def __init__(self, endpoint: str, baud: int = 57600, rate_hz: float = 10.0) -> None:
        if mavutil is None:
            raise RuntimeError("pymavlink is not installed. Use --endpoint sim or install requirements.txt.")

        self.endpoint = endpoint
        self.baud = baud
        self.rate_hz = rate_hz
        self.master: Any | None = None
        self.state = default_aircraft_state()
        self.state["links"]["activeEndpoint"] = endpoint
        self.events: asyncio.Queue[dict[str, Any]] = asyncio.Queue()

    def connect(self) -> None:
        self.master = mavutil.mavlink_connection(self.endpoint, baud=self.baud, autoreconnect=True)
        self.events.put_nowait(compact_event("INFO", f"Connected telemetry endpoint {self.endpoint}"))

    async def stream(self) -> AsyncIterator[dict[str, Any]]:
        if self.master is None:
            self.connect()

        assert self.master is not None
        publish_delay = 1.0 / max(self.rate_hz, 1.0)
        next_publish = 0.0

        while True:
            msg = await asyncio.to_thread(self.master.recv_match, blocking=True, timeout=0.25)
            current = asyncio.get_running_loop().time()

            if msg is None:
                last = int(self.state["links"].get("lastHeartbeatMs") or 0)
                if last and now_ms() - last > 3000:
                    self.state["connected"] = False
                if current >= next_publish:
                    next_publish = current + publish_delay
                    yield dict(self.state)
                continue

            for event in parse_mavlink_message(msg, self.state):
                self.events.put_nowait(event)

            if current >= next_publish:
                next_publish = current + publish_delay
                yield dict(self.state)

