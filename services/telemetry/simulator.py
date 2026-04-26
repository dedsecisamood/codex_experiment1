from __future__ import annotations

import asyncio
import math
from typing import AsyncIterator, Any

from .models import default_aircraft_state, now_ms


class SimulatorTelemetrySource:
    def __init__(self, rate_hz: float = 10.0) -> None:
        self.rate_hz = rate_hz
        self.state = default_aircraft_state()
        self.state["connected"] = True
        self.state["mode"] = "SIM_AUTO"
        self.state["links"]["activeEndpoint"] = "sim"

    async def stream(self) -> AsyncIterator[dict[str, Any]]:
        base_lat = 22.7010
        base_lon = 90.3535
        t = 0.0
        battery = 96.0
        delay = 1.0 / max(self.rate_hz, 1.0)

        while True:
            timestamp = now_ms()
            radius_deg = 0.006
            lat = base_lat + math.sin(t / 36.0) * radius_deg
            lon = base_lon + math.cos(t / 36.0) * radius_deg
            speed = 58.0 + math.sin(t / 9.0) * 12.0
            altitude = 170.0 + math.sin(t / 17.0) * 35.0
            heading = (math.degrees(math.atan2(math.cos(t / 36.0), -math.sin(t / 36.0))) + 360.0) % 360.0
            battery = max(12.0, battery - 0.003)

            self.state.update(
                {
                    "connected": True,
                    "armed": True,
                    "mode": "SIM_AUTO",
                    "timestampMs": timestamp,
                }
            )
            self.state["attitude"] = {
                "rollDeg": math.sin(t / 7.0) * 28.0,
                "pitchDeg": math.sin(t / 11.0) * 9.0,
                "yawDeg": heading,
            }
            self.state["position"] = {
                "lat": lat,
                "lon": lon,
                "relativeAltM": altitude,
                "headingDeg": heading,
                "groundSpeedMps": speed,
            }
            self.state["power"] = {
                "voltageV": 22.2 * (battery / 100.0),
                "currentA": 46.0 + math.sin(t / 5.0) * 9.0,
                "remainingPct": battery,
            }
            self.state["gps"] = {
                "primaryFix": 4,
                "primarySatellites": 14,
                "primaryHdop": 0.8,
                "secondaryFix": 4,
                "secondarySatellites": 12,
                "secondaryHdop": 1.1,
            }
            self.state["links"] = {
                "telemetryRssi": 86.0 + math.sin(t / 8.0) * 5.0,
                "rcRssi": 91.0 + math.cos(t / 10.0) * 4.0,
                "fpvRssi": 78.0 + math.sin(t / 6.0) * 8.0,
                "packetLossPct": max(0.0, 2.0 + math.sin(t / 12.0) * 2.0),
                "lastHeartbeatMs": timestamp,
                "latencyMs": 42.0 + math.sin(t / 3.0) * 9.0,
                "activeEndpoint": "sim",
            }

            yield dict(self.state)
            t += delay * 10.0
            await asyncio.sleep(delay)

