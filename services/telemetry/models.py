from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


Severity = str


def now_ms() -> int:
    import time

    return int(time.time() * 1000)


@dataclass
class SafetyAlert:
    id: str
    severity: Severity
    title: str
    message: str
    timestampMs: int
    active: bool = True

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "severity": self.severity,
            "title": self.title,
            "message": self.message,
            "timestampMs": self.timestampMs,
            "active": self.active,
        }


def default_aircraft_state() -> dict[str, Any]:
    timestamp = now_ms()
    return {
        "connected": False,
        "armed": False,
        "mode": "UNKNOWN",
        "timestampMs": timestamp,
        "attitude": {
            "rollDeg": 0.0,
            "pitchDeg": 0.0,
            "yawDeg": 0.0,
        },
        "position": {
            "lat": None,
            "lon": None,
            "relativeAltM": None,
            "headingDeg": None,
            "groundSpeedMps": None,
        },
        "power": {
            "voltageV": None,
            "currentA": None,
            "remainingPct": None,
        },
        "gps": {
            "primaryFix": None,
            "primarySatellites": None,
            "primaryHdop": None,
            "secondaryFix": None,
            "secondarySatellites": None,
            "secondaryHdop": None,
        },
        "links": {
            "telemetryRssi": None,
            "rcRssi": None,
            "fpvRssi": None,
            "packetLossPct": 0.0,
            "lastHeartbeatMs": 0,
            "latencyMs": None,
            "activeEndpoint": "sim",
        },
        "alerts": [],
    }


def compact_event(level: str, message: str, **extra: Any) -> dict[str, Any]:
    event = {
        "type": "event",
        "timestampMs": now_ms(),
        "level": level,
        "message": message,
    }
    event.update(extra)
    return event

