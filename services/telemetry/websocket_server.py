from __future__ import annotations

import asyncio
import base64
import hashlib
import json
import struct
from typing import Awaitable, Callable, Any


WS_GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"
MessageHandler = Callable[[dict[str, Any]], Awaitable[dict[str, Any]]]


class WebSocketProtocolError(Exception):
    pass


class WebSocketClient:
    def __init__(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        self.reader = reader
        self.writer = writer
        self.lock = asyncio.Lock()

    async def send_json(self, payload: dict[str, Any]) -> None:
        await self.send_text(json.dumps(payload, separators=(",", ":")))

    async def send_text(self, text: str) -> None:
        data = text.encode("utf-8")
        header = bytearray([0x81])
        length = len(data)
        if length < 126:
            header.append(length)
        elif length <= 0xFFFF:
            header.append(126)
            header.extend(struct.pack("!H", length))
        else:
            header.append(127)
            header.extend(struct.pack("!Q", length))
        async with self.lock:
            self.writer.write(bytes(header) + data)
            await self.writer.drain()

    async def close(self) -> None:
        try:
            self.writer.write(b"\x88\x00")
            await self.writer.drain()
        finally:
            self.writer.close()
            await self.writer.wait_closed()

    async def receive_json(self) -> dict[str, Any] | None:
        frame = await self._read_frame()
        if frame is None:
            return None
        opcode, payload = frame
        if opcode == 0x8:
            return None
        if opcode == 0x9:
            await self._send_pong(payload)
            return {}
        if opcode != 0x1:
            return {}
        if not payload:
            return {}
        return json.loads(payload.decode("utf-8"))

    async def _send_pong(self, payload: bytes) -> None:
        header = bytearray([0x8A, len(payload)])
        async with self.lock:
            self.writer.write(bytes(header) + payload)
            await self.writer.drain()

    async def _read_frame(self) -> tuple[int, bytes] | None:
        try:
            first = await self.reader.readexactly(2)
        except asyncio.IncompleteReadError:
            return None

        b1, b2 = first
        opcode = b1 & 0x0F
        masked = bool(b2 & 0x80)
        length = b2 & 0x7F
        if length == 126:
            length = struct.unpack("!H", await self.reader.readexactly(2))[0]
        elif length == 127:
            length = struct.unpack("!Q", await self.reader.readexactly(8))[0]
        mask = await self.reader.readexactly(4) if masked else b""
        payload = await self.reader.readexactly(length) if length else b""
        if masked:
            payload = bytes(byte ^ mask[index % 4] for index, byte in enumerate(payload))
        return opcode, payload


class WebSocketHub:
    def __init__(self, on_message: MessageHandler) -> None:
        self.on_message = on_message
        self.clients: set[WebSocketClient] = set()

    async def run(self, host: str, port: int) -> None:
        server = await asyncio.start_server(self._handle_connection, host, port)
        async with server:
            await server.serve_forever()

    async def broadcast_json(self, payload: dict[str, Any]) -> None:
        stale: list[WebSocketClient] = []
        for client in list(self.clients):
            try:
                await client.send_json(payload)
            except Exception:
                stale.append(client)
        for client in stale:
            self.clients.discard(client)

    async def _handle_connection(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        client: WebSocketClient | None = None
        try:
            path, headers = await _read_request(reader)
            if path != "/telemetry":
                _write_http_error(writer, 404, "Not Found")
                return
            key = headers.get("sec-websocket-key")
            if not key:
                _write_http_error(writer, 400, "Missing Sec-WebSocket-Key")
                return
            accept = base64.b64encode(hashlib.sha1((key + WS_GUID).encode("ascii")).digest()).decode("ascii")
            response = (
                "HTTP/1.1 101 Switching Protocols\r\n"
                "Upgrade: websocket\r\n"
                "Connection: Upgrade\r\n"
                f"Sec-WebSocket-Accept: {accept}\r\n"
                "\r\n"
            )
            writer.write(response.encode("ascii"))
            await writer.drain()

            client = WebSocketClient(reader, writer)
            self.clients.add(client)
            await client.send_json({"type": "backend", "status": "connected"})

            while True:
                message = await client.receive_json()
                if message is None:
                    break
                if not message:
                    continue
                result = await self.on_message(message)
                await client.send_json(result)
        except Exception:
            if client is not None:
                await client.send_json({"type": "backend", "status": "error"})
        finally:
            if client is not None:
                self.clients.discard(client)
                await client.close()
            else:
                writer.close()
                await writer.wait_closed()


async def _read_request(reader: asyncio.StreamReader) -> tuple[str, dict[str, str]]:
    raw = await reader.readuntil(b"\r\n\r\n")
    text = raw.decode("iso-8859-1")
    lines = text.split("\r\n")
    request_line = lines[0].split()
    if len(request_line) < 2:
        raise WebSocketProtocolError("Malformed request line.")
    path = request_line[1]
    headers: dict[str, str] = {}
    for line in lines[1:]:
        if not line or ":" not in line:
            continue
        key, value = line.split(":", 1)
        headers[key.strip().lower()] = value.strip()
    return path, headers


def _write_http_error(writer: asyncio.StreamWriter, status: int, text: str) -> None:
    body = text.encode("utf-8")
    writer.write(
        (
            f"HTTP/1.1 {status} {text}\r\n"
            "Connection: close\r\n"
            f"Content-Length: {len(body)}\r\n"
            "\r\n"
        ).encode("ascii")
        + body
    )

