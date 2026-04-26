from __future__ import annotations

from dataclasses import dataclass
from math import atan2, cos, radians, sin, sqrt
from typing import Any


MISSION_COMMANDS = {"WAYPOINT", "TAKEOFF", "LOITER", "RTL", "LAND", "PAYLOAD"}
PAYLOAD_ACTIONS = {"ARM_PAYLOAD", "RELEASE_PAYLOAD"}


@dataclass(frozen=True)
class MissionRules:
    min_alt_m: float = 30.0
    max_alt_m: float = 500.0
    min_payload_alt_m: float = 40.0
    max_distance_from_home_m: float = 10000.0
    min_waypoint_spacing_m: float = 20.0


class MissionValidationError(ValueError):
    pass


class MissionEngine:
    def __init__(self, rules: MissionRules | None = None) -> None:
        self.rules = rules or MissionRules()
        self.active_mission: list[dict[str, Any]] = []

    def validate(self, mission: list[dict[str, Any]], home: tuple[float, float] | None = None) -> list[str]:
        errors: list[str] = []
        if not mission:
            return ["Mission must contain at least one item."]

        last_point: tuple[float, float] | None = None
        for index, item in enumerate(mission):
            command = item.get("command")
            if command not in MISSION_COMMANDS:
                errors.append(f"Item {index + 1}: unsupported command {command!r}.")
                continue

            lat = item.get("lat")
            lon = item.get("lon")
            alt = item.get("altM")

            if command in {"WAYPOINT", "TAKEOFF", "LOITER", "PAYLOAD"}:
                if lat is None or lon is None:
                    errors.append(f"Item {index + 1}: latitude and longitude are required.")
                if alt is None:
                    errors.append(f"Item {index + 1}: altitude is required.")
                elif not self.rules.min_alt_m <= float(alt) <= self.rules.max_alt_m:
                    errors.append(
                        f"Item {index + 1}: altitude must be {self.rules.min_alt_m:.0f}-{self.rules.max_alt_m:.0f} m."
                    )

            if command == "PAYLOAD":
                action = item.get("payloadAction")
                if action not in PAYLOAD_ACTIONS:
                    errors.append(f"Item {index + 1}: payload action must be explicit.")
                if alt is not None and float(alt) < self.rules.min_payload_alt_m:
                    errors.append(
                        f"Item {index + 1}: payload action requires altitude >= {self.rules.min_payload_alt_m:.0f} m."
                    )

            if lat is not None and lon is not None:
                point = (float(lat), float(lon))
                if home is not None and distance_m(home, point) > self.rules.max_distance_from_home_m:
                    errors.append(f"Item {index + 1}: waypoint exceeds maximum range from home.")
                if last_point is not None and distance_m(last_point, point) < self.rules.min_waypoint_spacing_m:
                    errors.append(f"Item {index + 1}: waypoint spacing is below minimum safe spacing.")
                last_point = point

        return errors

    def upload(self, mission: list[dict[str, Any]], home: tuple[float, float] | None = None) -> dict[str, Any]:
        errors = self.validate(mission, home)
        if errors:
            raise MissionValidationError("; ".join(errors))
        self.active_mission = [dict(item) for item in mission]
        return {"accepted": True, "count": len(self.active_mission)}

    def download(self) -> list[dict[str, Any]]:
        return [dict(item) for item in self.active_mission]

    def clear(self) -> None:
        self.active_mission.clear()


def distance_m(a: tuple[float, float], b: tuple[float, float]) -> float:
    radius = 6371000.0
    lat1, lon1 = radians(a[0]), radians(a[1])
    lat2, lon2 = radians(b[0]), radians(b[1])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    h = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    return radius * 2 * atan2(sqrt(h), sqrt(1 - h))

