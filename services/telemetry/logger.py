from __future__ import annotations

import csv
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class FlightLogger:
    def __init__(self, log_dir: str | Path = "data/logs") -> None:
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        self.session_file = self.log_dir / f"flight-{stamp}.jsonl"

    def write(self, record_type: str, payload: dict[str, Any]) -> None:
        record = {
            "recordType": record_type,
            "writtenAt": datetime.now(timezone.utc).isoformat(),
            "payload": payload,
        }
        with self.session_file.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, separators=(",", ":")) + "\n")

    def telemetry(self, state: dict[str, Any]) -> None:
        self.write("telemetry", state)

    def command(self, command: str, result: dict[str, Any]) -> None:
        self.write("command", {"command": command, "result": result})

    def event(self, event: dict[str, Any]) -> None:
        self.write("event", event)

    def export_json(self) -> Path:
        output = self.session_file.with_suffix(".json")
        rows = []
        if self.session_file.exists():
            with self.session_file.open("r", encoding="utf-8") as handle:
                rows = [json.loads(line) for line in handle if line.strip()]
        with output.open("w", encoding="utf-8") as handle:
            json.dump(rows, handle, indent=2)
        return output

    def export_csv(self) -> Path:
        output = self.session_file.with_suffix(".csv")
        fields = [
            "writtenAt",
            "recordType",
            "timestampMs",
            "mode",
            "armed",
            "lat",
            "lon",
            "relativeAltM",
            "groundSpeedMps",
            "batteryRemainingPct",
            "alertCount",
        ]
        with output.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields)
            writer.writeheader()
            if not self.session_file.exists():
                return output
            with self.session_file.open("r", encoding="utf-8") as source:
                for line in source:
                    if not line.strip():
                        continue
                    record = json.loads(line)
                    payload = record.get("payload", {})
                    position = payload.get("position", {})
                    power = payload.get("power", {})
                    writer.writerow(
                        {
                            "writtenAt": record.get("writtenAt"),
                            "recordType": record.get("recordType"),
                            "timestampMs": payload.get("timestampMs"),
                            "mode": payload.get("mode"),
                            "armed": payload.get("armed"),
                            "lat": position.get("lat"),
                            "lon": position.get("lon"),
                            "relativeAltM": position.get("relativeAltM"),
                            "groundSpeedMps": position.get("groundSpeedMps"),
                            "batteryRemainingPct": power.get("remainingPct"),
                            "alertCount": len(payload.get("alerts", [])),
                        }
                    )
        return output

