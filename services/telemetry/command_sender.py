from __future__ import annotations

import os
from typing import Any

from .mission_engine import MissionEngine, MissionValidationError
from .models import now_ms


class CommandSender:
    def __init__(self, mission_engine: MissionEngine, mavlink_master: Any | None = None) -> None:
        self.mission_engine = mission_engine
        self.mavlink_master = mavlink_master
        self.payload_commands_enabled = os.getenv("GCI_ENABLE_PAYLOAD_COMMANDS") == "true"

    def handle(self, command: str, payload: dict[str, Any], state: dict[str, Any]) -> dict[str, Any]:
        try:
            if command == "connectTelemetry":
                return self._ok(command, "Backend connection is already active.")
            if command == "disconnectTelemetry":
                return self._ok(command, "Disconnect requested. Close the backend process to stop telemetry.")
            if command == "setFlightMode":
                return self._set_mode(str(payload.get("mode", "")))
            if command == "armVehicle":
                return self._arm(payload.get("confirmToken"), True)
            if command == "disarmVehicle":
                return self._arm(payload.get("confirmToken"), False)
            if command == "returnToHome":
                return self._set_mode("RTL")
            if command == "holdPosition":
                return self._set_mode("LOITER")
            if command == "startMission":
                return self._set_mode("AUTO")
            if command == "pauseMission":
                return self._set_mode("LOITER")
            if command == "uploadMission":
                return self._upload_mission(payload.get("mission", []), state)
            if command == "downloadMission":
                return self._ok(command, "Mission downloaded.", mission=self.mission_engine.download())
            if command == "clearMission":
                self.mission_engine.clear()
                return self._ok(command, "Mission cleared.")
            if command == "triggerPayload":
                return self._payload(payload, state)
            if command == "exportLog":
                return self._ok(command, "Log export is handled by the backend logger.")
            if command == "startReplay":
                return self._ok(command, "Replay command accepted. Select a log file in backend configuration.")
        except MissionValidationError as exc:
            return self._reject(command, str(exc))
        except Exception as exc:  # pragma: no cover - defensive boundary
            return self._reject(command, f"Command failed: {exc}")

        return self._reject(command, f"Unsupported command {command!r}.")

    def _set_mode(self, mode: str) -> dict[str, Any]:
        if not mode:
            return self._reject("setFlightMode", "Mode is required.")
        if self.mavlink_master is not None:
            # Hardware command path is intentionally narrow. Integrators should
            # verify mode mappings against the selected PX4/ArduPilot stack.
            mapping = self.mavlink_master.mode_mapping()
            if mode not in mapping:
                return self._reject("setFlightMode", f"Mode {mode} is not available on this vehicle.")
            self.mavlink_master.set_mode(mapping[mode])
        return self._ok("setFlightMode", f"Mode command accepted: {mode}.")

    def _arm(self, token: Any, armed: bool) -> dict[str, Any]:
        expected = "ARM" if armed else "DISARM"
        if token != expected:
            return self._reject("armVehicle" if armed else "disarmVehicle", f"Confirmation token must be {expected}.")
        if self.mavlink_master is not None:
            self.mavlink_master.arducopter_arm() if armed else self.mavlink_master.arducopter_disarm()
        return self._ok("armVehicle" if armed else "disarmVehicle", f"{expected} command accepted.")

    def _upload_mission(self, mission: list[dict[str, Any]], state: dict[str, Any]) -> dict[str, Any]:
        position = state.get("position", {})
        home = None
        if position.get("lat") is not None and position.get("lon") is not None:
            home = (float(position["lat"]), float(position["lon"]))
        result = self.mission_engine.upload(mission, home=home)
        return self._ok("uploadMission", f"Mission accepted with {result['count']} items.", **result)

    def _payload(self, payload: dict[str, Any], state: dict[str, Any]) -> dict[str, Any]:
        if payload.get("confirmToken") != "PAYLOAD":
            return self._reject("triggerPayload", "Confirmation token must be PAYLOAD.")
        if not state.get("armed"):
            return self._reject("triggerPayload", "Vehicle must be armed before a payload event can be recorded.")
        gps = state.get("gps", {})
        if int(gps.get("primaryFix") or 0) < 3:
            return self._reject("triggerPayload", "Reliable GPS fix is required.")
        alt = state.get("position", {}).get("relativeAltM")
        if alt is None or float(alt) < 40.0:
            return self._reject("triggerPayload", "Minimum payload-event altitude is 40 m.")
        if not self.payload_commands_enabled:
            return self._ok(
                "triggerPayload",
                "Research payload event logged. No actuator command is mapped by default.",
                actuatorCommandSent=False,
            )
        return self._reject(
            "triggerPayload",
            "Payload actuator mapping is not configured in this scaffold. Add hardware-specific mapping after bench validation.",
        )

    @staticmethod
    def _ok(command: str, message: str, **extra: Any) -> dict[str, Any]:
        result = {
            "type": "commandAck",
            "accepted": True,
            "command": command,
            "message": message,
            "timestampMs": now_ms(),
        }
        result.update(extra)
        return result

    @staticmethod
    def _reject(command: str, message: str) -> dict[str, Any]:
        return {
            "type": "commandAck",
            "accepted": False,
            "command": command,
            "message": message,
            "timestampMs": now_ms(),
        }

