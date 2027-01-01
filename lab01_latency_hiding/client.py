"""
Lab 01 - Architecting Latency Hiding (Client)
Supports:
  - Mode A: Traditional Server-Side Validation (every form submission incurs WAN RTT).
  - Mode B: Latency Hiding via Code-on-Demand (downloads validation script once from server,
            validates locally in <1ms, only sends valid payloads over WAN).
"""

from __future__ import annotations

import hashlib
import json
import re
import socket
import time
from typing import Any, Callable, Dict, List, Tuple


class RegistrationClient:
    """TCP Client supporting Server-Side and Code-Shipped Local Validation modes."""

    def __init__(self, host: str = "127.0.0.1", port: int = 9001):
        self.host = host
        self.port = port
        self._local_validator: Callable[[Dict[str, Any]], Tuple[bool, List[str]]] | None = None
        self.validator_download_ms: float = 0.0

    def _rpc(self, payload: Dict[str, Any]) -> Tuple[Dict[str, Any], float]:
        t0 = time.perf_counter()
        with socket.create_connection((self.host, self.port), timeout=5.0) as sock:
            sock.sendall((json.dumps(payload) + "\n").encode("utf-8"))
            buf = bytearray()
            while True:
                chunk = sock.recv(4096)
                if not chunk:
                    break
                buf.extend(chunk)
                if b"\n" in chunk:
                    break
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        return json.loads(buf.decode("utf-8")), elapsed_ms

    def fetch_client_validator(self) -> Tuple[bool, float]:
        """Client-Server Split: Download validation code (SHA-256 verified) into restricted sandbox."""
        resp, elapsed_ms = self._rpc({"action": "GET_VALIDATOR"})
        self.validator_download_ms = elapsed_ms
        if resp.get("status") != "OK":
            return False, elapsed_ms

        code = resp["code"]
        expected_hash = resp["sha256"]
        actual_hash = hashlib.sha256(code.encode("utf-8")).hexdigest()
        if actual_hash != expected_hash:
            raise ValueError("Integrity check failed for shipped validation code!")

        # Restricted execution namespace for shipped mobile code
        safe_builtins = {
            "str": str,
            "int": int,
            "len": len,
            "ValueError": ValueError,
            "TypeError": TypeError,
            "__import__": lambda name, *args, **kwargs: re if name == "re" else None,
        }
        sandbox: Dict[str, Any] = {"__builtins__": safe_builtins, "re": re}
        exec(compile(code, "<shipped_validator>", "exec"), sandbox, sandbox)
        self._local_validator = sandbox["validate_registration"]
        return True, elapsed_ms

    def submit_server_side(self, form_data: Dict[str, Any]) -> Dict[str, Any]:
        """Centralized Baseline: transmit directly to server without local validation."""
        resp, elapsed_ms = self._rpc({"action": "REGISTER", "data": form_data})
        return {
            "mode": "SERVER_SIDE",
            "validated_locally": False,
            "network_calls": 1,
            "latency_ms": elapsed_ms,
            "status": resp.get("status"),
            "errors": resp.get("errors", []),
            "message": resp.get("message", ""),
        }

    def submit_local_validated(self, form_data: Dict[str, Any]) -> Dict[str, Any]:
        """Client-Server Split: validate syntax locally first using SHA-256 verified code."""
        if self._local_validator is None:
            self.fetch_client_validator()

        t0 = time.perf_counter()
        assert self._local_validator is not None
        is_valid, errors = self._local_validator(form_data)
        local_ms = (time.perf_counter() - t0) * 1000.0

        if not is_valid:
            return {
                "mode": "LOCAL_VALIDATED",
                "validated_locally": True,
                "network_calls": 0,
                "latency_ms": local_ms,
                "status": "REJECTED_LOCALLY",
                "errors": errors,
                "message": "Caught locally without WAN round-trip.",
            }

        resp, net_ms = self._rpc({"action": "REGISTER", "data": form_data})
        return {
            "mode": "LOCAL_VALIDATED",
            "validated_locally": True,
            "network_calls": 1,
            "latency_ms": local_ms + net_ms,
            "status": resp.get("status"),
            "errors": resp.get("errors", []),
            "message": resp.get("message", ""),
        }
