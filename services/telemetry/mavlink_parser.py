from __future__ import annotations

import math
from typing import Any

from .models import now_ms

try:
    from pymavlink import mavutil
except Exception:  # pragma: no cover - optional hardware dependency
    mavutil = None


def _msg_type(msg: Any) -> str:
    if hasattr(msg, "get_type"):
        return str(msg.get_type())
    return str(getattr(msg, "type", "UNKNOWN"))


def _safe_float(value: Any) -> float | None:
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _gps_hdop(raw: Any) -> float | None:
    if raw is None or raw == 65535:
        return None
    return float(raw) / 100.0


def parse_mavlink_message(msg: Any, state: dict[str, Any]) -> list[dict[str, Any]]:
    """Merge a MAVLink message into the canonical aircraft state.

    The parser accepts real pymavlink message objects and small test doubles with
    matching attributes. It returns operator-facing events generated from the
    message, such as STATUSTEXT.
    """

    events: list[dict[str, Any]] = []
    msg_type = _msg_type(msg)
    timestamp = now_ms()
    state["timestampMs"] = timestamp

    if msg_type == "HEARTBEAT":
        state["connected"] = True
        state["links"]["lastHeartbeatMs"] = timestamp

        if mavutil is not None:
            try:
                state["mode"] = mavutil.mode_string_v10(msg)
            except Exception:
                state["mode"] = state.get("mode", "UNKNOWN")

            safety_armed = mavutil.mavlink.MAV_MODE_FLAG_SAFETY_ARMED
            state["armed"] = bool(getattr(msg, "base_mode", 0) & safety_armed)
        else:
            state["mode"] = getattr(msg, "mode", state.get("mode", "UNKNOWN"))
            state["armed"] = bool(getattr(msg, "armed", state.get("armed", False)))

    elif msg_type == "ATTITUDE":
        state["attitude"] = {
            "rollDeg": math.degrees(float(getattr(msg, "roll", 0.0))),
            "pitchDeg": math.degrees(float(getattr(msg, "pitch", 0.0))),
            "yawDeg": math.degrees(float(getattr(msg, "yaw", 0.0))),
        }

    elif msg_type == "GLOBAL_POSITION_INT":
        heading_raw = getattr(msg, "hdg", 65535)
        state["position"].update(
            {
                "lat": float(getattr(msg, "lat")) / 1e7,
                "lon": float(getattr(msg, "lon")) / 1e7,
                "relativeAltM": float(getattr(msg, "relative_alt", 0)) / 1000.0,
                "headingDeg": None if heading_raw == 65535 else float(heading_raw) / 100.0,
            }
        )

    elif msg_type == "VFR_HUD":
        state["position"].update(
            {
                "groundSpeedMps": _safe_float(getattr(msg, "groundspeed", None)),
                "relativeAltM": _safe_float(getattr(msg, "alt", None)),
                "headingDeg": _safe_float(getattr(msg, "heading", None)),
            }
        )
        throttle = _safe_float(getattr(msg, "throttle", None))
        if throttle is not None:
            state.setdefault("propulsion", {})["throttlePct"] = throttle

    elif msg_type == "SYS_STATUS":
        voltage = getattr(msg, "voltage_battery", None)
        current = getattr(msg, "current_battery", None)
        remaining = getattr(msg, "battery_remaining", None)
        state["power"].update(
            {
                "voltageV": None if voltage in (None, 65535) else float(voltage) / 1000.0,
                "currentA": None if current in (None, -1) else float(current) / 100.0,
                "remainingPct": None if remaining in (None, -1) else float(remaining),
            }
        )

    elif msg_type == "BATTERY_STATUS":
        voltages = getattr(msg, "voltages", []) or []
        valid = [v for v in voltages if v not in (0, 65535)]
        if valid:
            state["power"]["voltageV"] = sum(valid) / 1000.0
        current = getattr(msg, "current_battery", None)
        if current not in (None, -1):
            state["power"]["currentA"] = float(current) / 100.0
        remaining = getattr(msg, "battery_remaining", None)
        if remaining not in (None, -1):
            state["power"]["remainingPct"] = float(remaining)

    elif msg_type == "GPS_RAW_INT":
        state["gps"].update(
            {
                "primaryFix": getattr(msg, "fix_type", None),
                "primarySatellites": getattr(msg, "satellites_visible", None),
                "primaryHdop": _gps_hdop(getattr(msg, "eph", None)),
            }
        )

    elif msg_type == "GPS2_RAW":
        state["gps"].update(
            {
                "secondaryFix": getattr(msg, "fix_type", None),
                "secondarySatellites": getattr(msg, "satellites_visible", None),
                "secondaryHdop": _gps_hdop(getattr(msg, "eph", None)),
            }
        )

    elif msg_type == "RC_CHANNELS":
        rssi = getattr(msg, "rssi", None)
        state["links"]["rcRssi"] = None if rssi in (None, 255) else round(float(rssi) / 254.0 * 100.0, 1)

    elif msg_type == "RADIO_STATUS":
        rssi = getattr(msg, "rssi", None)
        remrssi = getattr(msg, "remrssi", None)
        state["links"]["telemetryRssi"] = None if rssi is None else round(float(rssi) / 254.0 * 100.0, 1)
        if remrssi is not None:
            state["links"]["remoteTelemetryRssi"] = round(float(remrssi) / 254.0 * 100.0, 1)
        rxerrors = float(getattr(msg, "rxerrors", 0) or 0)
        fixed = float(getattr(msg, "fixed", 0) or 0)
        total = rxerrors + fixed
        if total > 0:
            state["links"]["packetLossPct"] = round(rxerrors / total * 100.0, 2)

    elif msg_type == "STATUSTEXT":
        text = getattr(msg, "text", "").strip()
        severity = getattr(msg, "severity", None)
        if text:
            events.append(
                {
                    "type": "statustext",
                    "timestampMs": timestamp,
                    "severity": severity,
                    "message": text,
                }
            )

    elif msg_type.startswith("MISSION_"):
        events.append(
            {
                "type": "mission",
                "timestampMs": timestamp,
                "message": msg_type,
            }
        )

    return events

