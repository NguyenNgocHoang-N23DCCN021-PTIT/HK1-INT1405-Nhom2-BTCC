"""
Lab 02 (Part A) - Binary RPC Client Stub & Server Stub with Big-Endian Marshaling
Distributed Systems (INT1405 - Lecture 02: Communication & Naming)

Demonstrates:
  - Shared IDL procedure opcodes & binary wire format (Big-Endian network byte order via struct)
  - Client Stub: marshals typed arguments into bytes, sends over TCP socket, unmarshals reply
  - Server Stub: receives wire frame, unmarshals arguments, dispatches local procedure, returns marshaled result
  - End-to-end call trace showing exact Big-Endian hex payload & unmarshaled results
"""

from __future__ import annotations

import socket
import struct
import threading
from typing import Any, Callable, Dict, List, Optional, Tuple

# Shared IDL Opcodes (Client Stub & Server Stub compiled from identical interface spec)
OP_ADD = 1               # int32 add(int32 a, int32 b)
OP_REGISTER = 2          # bool  register(str name, str ip, uint16 port)
OP_LOOKUP = 3            # (str ip, uint16 port) lookup(str name)

STATUS_OK = 0
STATUS_NOT_FOUND = 1
STATUS_ERROR = 2


def _pack_str(text: str) -> bytes:
    raw = text.encode("utf-8")
    return struct.pack("!H", len(raw)) + raw


def _unpack_str(buf: bytes, offset: int) -> Tuple[str, int]:
    (length,) = struct.unpack_from("!H", buf, offset)
    offset += 2
    text = buf[offset : offset + length].decode("utf-8")
    return text, offset + length


def _recv_exact(sock: socket.socket, n: int) -> bytes:
    data = bytearray()
    while len(data) < n:
        chunk = sock.recv(n - len(data))
        if not chunk:
            raise ConnectionError("Unexpected EOF while reading RPC frame")
        data.extend(chunk)
    return bytes(data)


class RPCServerStub:
    """Server-side RPC Stub: unmarshals Big-Endian TCP frames and dispatches local service."""

    def __init__(self, logger: Optional[Callable[[str], None]] = None):
        self.host = "127.0.0.1"
        self.port = 0
        self.logger = logger or (lambda _: None)
        self.registry: Dict[str, Tuple[str, int]] = {}
        self._lock = threading.Lock()
        self._sock: Optional[socket.socket] = None
        self._running = False
        self._thread: Optional[threading.Thread] = None

    def start(self) -> int:
        self._sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self._sock.bind((self.host, 0))
        self.port = self._sock.getsockname()[1]
        self._sock.listen(16)
        self._sock.settimeout(0.25)
        self._running = True
        self._thread = threading.Thread(target=self._serve, daemon=True)
        self._thread.start()
        return self.port

    def stop(self) -> None:
        self._running = False
        if self._sock:
            try:
                self._sock.close()
            except OSError:
                pass
        if self._thread:
            self._thread.join(timeout=1.5)

    def _serve(self) -> None:
        assert self._sock is not None
        while self._running:
            try:
                conn, _ = self._sock.accept()
            except socket.timeout:
                continue
            except OSError:
                break
            threading.Thread(target=self._handle_call, args=(conn,), daemon=True).start()

    def _handle_call(self, conn: socket.socket) -> None:
        try:
            (frame_len,) = struct.unpack("!I", _recv_exact(conn, 4))
            payload = _recv_exact(conn, frame_len)
            opcode, req_id = struct.unpack_from("!BI", payload, 0)
            offset = 5

            if opcode == OP_ADD:
                a, b = struct.unpack_from("!ii", payload, offset)
                result = a + b
                self.logger(f"  [RPC SERVER STUB] Unmarshaled ADD(req={req_id}, a={a}, b={b}) -> {result}")
                body = struct.pack("!BIi", STATUS_OK, req_id, result)
            elif opcode == OP_REGISTER:
                name, offset = _unpack_str(payload, offset)
                ip, offset = _unpack_str(payload, offset)
                (svc_port,) = struct.unpack_from("!H", payload, offset)
                with self._lock:
                    self.registry[name] = (ip, svc_port)
                self.logger(f"  [RPC SERVER STUB] Unmarshaled REGISTER(req={req_id}, '{name}' -> {ip}:{svc_port})")
                body = struct.pack("!BIB", STATUS_OK, req_id, 1)
            elif opcode == OP_LOOKUP:
                name, offset = _unpack_str(payload, offset)
                with self._lock:
                    entry = self.registry.get(name)
                if entry is None:
                    self.logger(f"  [RPC SERVER STUB] LOOKUP(req={req_id}, '{name}') -> NOT_FOUND")
                    body = struct.pack("!BI", STATUS_NOT_FOUND, req_id)
                else:
                    ip, svc_port = entry
                    self.logger(f"  [RPC SERVER STUB] LOOKUP(req={req_id}, '{name}') -> {ip}:{svc_port}")
                    body = struct.pack("!BI", STATUS_OK, req_id) + _pack_str(ip) + struct.pack("!H", svc_port)
            else:
                body = struct.pack("!BI", STATUS_ERROR, req_id)

            conn.sendall(struct.pack("!I", len(body)) + body)
        except (OSError, ConnectionError, struct.error):
            pass
        finally:
            conn.close()


class RPCClientStub:
    """Client-side RPC Stub hiding socket I/O and Big-Endian parameter marshaling."""

    def __init__(self, host: str = "127.0.0.1", port: int = 0, logger: Optional[Callable[[str], None]] = None):
        self.host = host
        self.port = port
        self.logger = logger or (lambda _: None)
        self._seq = 0
        self.trace_log: List[str] = []

    def _call(self, opcode: int, args_bytes: bytes, label: str) -> Tuple[int, bytes]:
        self._seq += 1
        req_id = self._seq
        frame_body = struct.pack("!BI", opcode, req_id) + args_bytes
        wire = struct.pack("!I", len(frame_body)) + frame_body
        hex_preview = wire.hex(" ").upper()
        msg = f"  [RPC CLIENT STUB] Call #{req_id} {label} | Big-Endian Wire ({len(wire)}B): {hex_preview[:56]}"
        self.trace_log.append(msg)
        self.logger(msg)
        with socket.create_connection((self.host, self.port), timeout=2.0) as s:
            s.sendall(wire)
            (resp_len,) = struct.unpack("!I", _recv_exact(s, 4))
            resp = _recv_exact(s, resp_len)
        status, resp_id = struct.unpack_from("!BI", resp, 0)
        assert resp_id == req_id, "RPC request ID mismatch"
        return status, resp[5:]

    def add(self, a: int, b: int) -> int:
        status, body = self._call(OP_ADD, struct.pack("!ii", a, b), f"ADD({a}, {b})")
        if status != STATUS_OK:
            raise RuntimeError(f"RPC ADD failed with status={status}")
        (val,) = struct.unpack("!i", body)
        return val

    def register_service(self, name: str, ip: str, port: int) -> bool:
        args = _pack_str(name) + _pack_str(ip) + struct.pack("!H", port)
        status, body = self._call(OP_REGISTER, args, f"REGISTER('{name}', '{ip}', {port})")
        return status == STATUS_OK and body == b"\x01"

    def lookup_service(self, name: str) -> Optional[Tuple[str, int]]:
        status, body = self._call(OP_LOOKUP, _pack_str(name), f"LOOKUP('{name}')")
        if status == STATUS_NOT_FOUND:
            return None
        if status != STATUS_OK:
            raise RuntimeError(f"RPC LOOKUP failed with status={status}")
        ip, off = _unpack_str(body, 0)
        (port,) = struct.unpack_from("!H", body, off)
        return ip, port
