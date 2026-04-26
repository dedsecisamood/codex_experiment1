from __future__ import annotations

from dataclasses import dataclass
from math import radians, sin, cos, sqrt, atan2
from typing import Any

from .models import SafetyAlert, now_ms


@dataclass(frozen=True)
class SafetyThresholds:
    heartbeat_timeout_ms: int = 3000
    low_battery_pct: float = 22.0
    critical_battery_pct: float = 15.0
    min_gps_fix: int = 3
    min_satellites: int = 8
    max_hdop: float = 2.5
    max_roll_deg: float = 65.0
    max_pitch_deg: float = 45.0
    max_range_m: float = 10000.0


class SafetyMonitor:
    def __init__(self, thresholds: SafetyThresholds | None = None) -> None:
        self.thresholds = thresholds or SafetyThresholds()
        self.home: tuple[float, float] | None = None

    def evaluate(self, state: dict[str, Any]) -> list[dict[str, Any]]:
        timestamp = now_ms()
        alerts: list[SafetyAlert] = []

        links = state.get("links", {})
        last_heartbeat = int(links.get("lastHeartbeatMs") or 0)
        connected = bool(state.get("connected"))
        if not connected or not last_heartbeat or timestamp - last_heartbeat > self.thresholds.heartbeat_timeout_ms:
            alerts.append(
                SafetyAlert(
                    id="telemetry-stale",
                    severity="CRITICAL",
                    title="Telemetry stale",
                    message="No recent MAVLink heartbeat. Treat aircraft state as unknown.",
                    timestampMs=timestamp,
                )
            )

        packet_loss = links.get("packetLossPct")
        if packet_loss is not None and float(packet_loss) >= 20.0:
            alerts.append(
                SafetyAlert(
                    id="packet-loss",
                    severity="WARNING",
                    title="High packet loss",
                    message=f"Telemetry packet loss is {float(packet_loss):.1f}%.",
                    timestampMs=timestamp,
                )
            )

        power = state.get("power", {})
        remaining = power.get("remainingPct")
        if remaining is not None:
            pct = float(remaining)
            if pct <= self.thresholds.critical_battery_pct:
                alerts.append(
                    SafetyAlert(
                        id="battery-critical",
                        severity="CRITICAL",
                        title="Battery critical",
                        message=f"Battery remaining is {pct:.0f}%. Execute recovery plan.",
                        timestampMs=timestamp,
                    )
                )
            elif pct <= self.thresholds.low_battery_pct:
                alerts.append(
                    SafetyAlert(
                        id="battery-low",
                        severity="WARNING",
                        title="Battery low",
                        message=f"Battery remaining is {pct:.0f}%. Prepare return-to-home.",
                        timestampMs=timestamp,
                    )
                )

        gps = state.get("gps", {})
        fix = gps.get("primaryFix")
        satellites = gps.get("primarySatellites")
        hdop = gps.get("primaryHdop")
        if fix is None or int(fix) < self.thresholds.min_gps_fix:
            alerts.append(
                SafetyAlert(
                    id="gps-fix",
                    severity="CRITICAL",
                    title="GPS fix degraded",
                    message="Primary GPS does not have a reliable 3D fix.",
                    timestampMs=timestamp,
                )
            )
        if satellites is not None and int(satellites) < self.thresholds.min_satellites:
            alerts.append(
                SafetyAlert(
                    id="gps-satellites",
                    severity="WARNING",
                    title="Low GPS satellite count",
                    message=f"Primary GPS reports {satellites} satellites.",
                    timestampMs=timestamp,
                )
            )
        if hdop is not None and float(hdop) > self.thresholds.max_hdop:
            alerts.append(
                SafetyAlert(
                    id="gps-hdop",
                    severity="WARNING",
                    title="GPS accuracy degraded",
                    message=f"Primary GPS HDOP is {float(hdop):.1f}.",
                    timestampMs=timestamp,
                )
            )

        attitude = state.get("attitude", {})
        roll = abs(float(attitude.get("rollDeg") or 0.0))
        pitch = abs(float(attitude.get("pitchDeg") or 0.0))
        if roll > self.thresholds.max_roll_deg or pitch > self.thresholds.max_pitch_deg:
            alerts.append(
                SafetyAlert(
                    id="attitude-limit",
                    severity="WARNING",
                    title="Attitude limit",
                    message=f"Attitude high: roll {roll:.0f} deg, pitch {pitch:.0f} deg.",
                    timestampMs=timestamp,
                )
            )

        position = state.get("position", {})
        lat = position.get("lat")
        lon = position.get("lon")
        if lat is not None and lon is not None:
            current = (float(lat), float(lon))
            if self.home is None and fix is not None and int(fix) >= self.thresholds.min_gps_fix:
                self.home = current
            if self.home is not None:
                distance = _distance_m(self.home, current)
                if distance > self.thresholds.max_range_m:
                    alerts.append(
                        SafetyAlert(
                            id="range-limit",
                            severity="CRITICAL",
                            title="Range limit exceeded",
                            message=f"Aircraft is {distance / 1000.0:.1f} km from home.",
                            timestampMs=timestamp,
                        )
                    )

        return [alert.to_dict() for alert in alerts]


def _distance_m(a: tuple[float, float], b: tuple[float, float]) -> float:
    radius = 6371000.0
    lat1, lon1 = radians(a[0]), radians(a[1])
    lat2, lon2 = radians(b[0]), radians(b[1])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    h = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    return radius * 2 * atan2(sqrt(h), sqrt(1 - h))

