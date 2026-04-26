from __future__ import annotations

import asyncio
import json
from pathlib import Path
from typing import AsyncIterator, Any


async def replay_log(path: str | Path, rate_hz: float = 10.0) -> AsyncIterator[dict[str, Any]]:
    delay = 1.0 / max(rate_hz, 1.0)
    with Path(path).open("r", encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            record = json.loads(line)
            if record.get("recordType") == "telemetry":
                yield record["payload"]
                await asyncio.sleep(delay)

