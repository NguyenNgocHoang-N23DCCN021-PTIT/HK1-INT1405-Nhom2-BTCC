"""
Lab 01 - Architecting Latency Hiding (Server)
Distributed Systems (Tanenbaum & Van Steen, 2nd Ed. - Ch. 1 & Ch. 3.5)

TCP Socket Registration Server with configurable simulated WAN latency.
Supports:
  - GET_VALIDATOR: Ships client-side validation code (Code-on-Demand) to hide WAN latency.
  - REGISTER: Performs authoritative server-side validation and stores valid registrations.
"""

from __future__ import annotations

import hashlib
import json
import re
import socket
import threading
import time
from typing import Any, Dict, List, Tuple

# Validation code shipped from server to client (Code-on-Demand paradigm)
CLIENT_VALIDATOR_CODE = '''
import re

def validate_registration(data):
    """Locally validate registration form fields before WAN transmission."""
    errors = []
    username = ("" if data.get("username") is None else str(data.get("username"))).strip()
    email = ("" if data.get("email") is None else str(data.get("email"))).strip()
    password = "" if data.get("password") is None else str(data.get("password"))
    phone = ("" if data.get("phone") is None else str(data.get("phone"))).strip()
    age_raw = data.get("age", "")

    if not re.match(r"^[A-Za-z0-9_]{4,20}$", username):
        errors.append("username must be 4-20 alphanumeric/underscore chars")
    if not re.match(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Za-z]{2,}$", email):
        errors.append("invalid email format")
    if len(password) < 8 or not re.search(r"[A-Z]", password) or not re.search(r"\\d", password):
        errors.append("password must be >=8 chars with >=1 uppercase and >=1 digit")
    if not re.match(r"^\\+?\\d{9,15}$", phone):
        errors.append("phone must be 9-15 digits (optional leading +)")
    try:
        age = int(age_raw)
        if age < 13 or age > 120:
            errors.append("age must be between 13 and 120")
    except (ValueError, TypeError):
        errors.append("age must be an integer")

    return (len(errors) == 0, errors)
'''.strip()


def server_validate(data: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """Authoritative server-side validation (always enforced on server)."""
    errors: List[str] = []
    username = ("" if data.get("username") is None else str(data.get("username"))).strip()
    email = ("" if data.get("email") is None else str(data.get("email"))).strip()
    password = "" if data.get("password") is None else str(data.get("password"))
    phone = ("" if data.get("phone") is None else str(data.get("phone"))).strip()
    age_raw = data.get("age", "")

    if not re.match(r"^[A-Za-z0-9_]{4,20}$", username):
        errors.append("username must be 4-20 alphanumeric/underscore chars")
    if not re.match(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$", email):
        errors.append("invalid email format")
    if len(password) < 8 or not re.search(r"[A-Z]", password) or not re.search(r"\d", password):
        errors.append("password must be >=8 chars with >=1 uppercase and >=1 digit")
    if not re.match(r"^\+?\d{9,15}$", phone):
        errors.append("phone must be 9-15 digits (optional leading +)")
    try:
        age = int(age_raw)
        if age < 13 or age > 120:
            errors.append("age must be between 13 and 120")
    except (ValueError, TypeError):
        errors.append("age must be an integer")

    return (len(errors) == 0, errors)


class RegistrationServer:
    """Multi-threaded TCP Registration Server simulating WAN round-trip latency."""

    def __init__(self, host: str = "127.0.0.1", port: int = 0, wan_rtt_ms: float = 200.0):
        self.host = host
        self.port = port
        self.wan_rtt_ms = wan_rtt_ms
        self._sock: socket.socket | None = None
        self._running = False
        self._thread: threading.Thread | None = None
        self._lock = threading.Lock()
        self.registered_users: Dict[str, Dict[str, Any]] = {}
        self.stats = {
            "total_requests": 0,
            "register_attempts": 0,
            "rejected_requests": 0,
            "validator_downloads": 0,
        }

    def start(self) -> int:
        self._sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self._sock.bind((self.host, self.port))
        self.port = self._sock.getsockname()[1]
        self._sock.listen(16)
        self._sock.settimeout(0.5)
        self._running = True
        self._thread = threading.Thread(target=self._accept_loop, daemon=True)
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
            self._thread.join(timeout=2.0)

    def reset_stats(self) -> None:
        with self._lock:
            self.registered_users.clear()
            for k in self.stats:
                self.stats[k] = 0

    def _accept_loop(self) -> None:
        assert self._sock is not None
        while self._running:
            try:
                conn, addr = self._sock.accept()
            except socket.timeout:
                continue
            except OSError:
                break
            t = threading.Thread(target=self._handle_client, args=(conn,), daemon=True)
            t.start()

    def _handle_client(self, conn: socket.socket) -> None:
        try:
            raw = self._recv_line(conn)
            if not raw:
                return
            # Simulate WAN propagation delay (half RTT uplink + half RTT downlink)
            time.sleep(self.wan_rtt_ms / 1000.0)
            req = json.loads(raw)
            action = req.get("action")

            with self._lock:
                self.stats["total_requests"] += 1

            if action == "GET_VALIDATOR":
                with self._lock:
                    self.stats["validator_downloads"] += 1
                checksum = hashlib.sha256(CLIENT_VALIDATOR_CODE.encode("utf-8")).hexdigest()
                resp = {
                    "status": "OK",
                    "code": CLIENT_VALIDATOR_CODE,
                    "sha256": checksum,
                    "version": "1.0",
                }
            elif action == "REGISTER":
                payload = req.get("data", {})
                with self._lock:
                    self.stats["register_attempts"] += 1
                ok, errors = server_validate(payload)
                if not ok:
                    with self._lock:
                        self.stats["rejected_requests"] += 1
                    resp = {"status": "ERROR", "errors": errors}
                else:
                    username = payload["username"].strip()
                    with self._lock:
                        if username in self.registered_users:
                            self.stats["rejected_requests"] += 1
                            resp = {"status": "ERROR", "errors": ["username already taken"]}
                        else:
                            self.registered_users[username] = {
                                "email": payload["email"].strip(),
                                "phone": payload["phone"].strip(),
                                "age": int(payload["age"]),
                            }
                            resp = {
                                "status": "CREATED",
                                "message": f"User '{username}' registered successfully.",
                            }
            else:
                resp = {"status": "ERROR", "errors": [f"Unknown action: {action}"]}

            conn.sendall((json.dumps(resp) + "\n").encode("utf-8"))
        except Exception as exc:
            try:
                conn.sendall((json.dumps({"status": "ERROR", "errors": [str(exc)]}) + "\n").encode("utf-8"))
            except OSError:
                pass
        finally:
            conn.close()

    @staticmethod
    def _recv_line(conn: socket.socket) -> str:
        buf = bytearray()
        while True:
            chunk = conn.recv(4096)
            if not chunk:
                break
            buf.extend(chunk)
            if b"\n" in chunk:
                break
        return buf.decode("utf-8", errors="replace").strip()
