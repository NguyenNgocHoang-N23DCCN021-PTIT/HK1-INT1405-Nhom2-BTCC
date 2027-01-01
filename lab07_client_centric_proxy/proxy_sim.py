"""
Lab 07 - Client-Centric Consistency Session Proxy Simulator
Distributed Systems (Tanenbaum & Van Steen, 2nd Ed. - Ch. 7.3 & 7.5.5)

Architecture:
  - 3 Replicated Key-Value Server Stores (S1, S2, S3) running on TCP sockets
  - Client Session Proxy maintaining dual session vectors: V_read & V_write
  - Enforces Read-Your-Writes (ReplicaClock >= V_write) and Monotonic Reads (ReplicaClock >= V_read)
  - Detects stale replicas, stalls client reads, fetches missing Write Sets from up-to-date peers,
    applies them to the stale replica, and serves a consistent read!
"""

from __future__ import annotations

import json
import socket
import threading
from typing import Any, Callable, Dict, List, Optional, Tuple


def vec_gte(v1: List[int], v2: List[int]) -> bool:
    """Return True iff v1 >= v2 component-wise."""
    return all(a >= b for a, b in zip(v1, v2))


def vec_max(v1: List[int], v2: List[int]) -> List[int]:
    return [max(a, b) for a, b in zip(v1, v2)]


def fmt_vec(v: List[int]) -> str:
    return "(" + ", ".join(str(x) for x in v) + ")"


def tcp_rpc(host: str, port: int, msg: Dict[str, Any], timeout: float = 2.0) -> Dict[str, Any]:
    with socket.create_connection((host, port), timeout=timeout) as s:
        s.settimeout(timeout)
        s.sendall((json.dumps(msg) + "\n").encode("utf-8"))
        buf = bytearray()
        while True:
            chunk = s.recv(4096)
            if not chunk:
                break
            buf.extend(chunk)
            if b"\n" in chunk:
                break
    return json.loads(buf.decode("utf-8"))


class ReplicaStoreServer:
    """Replicated Key-Value Store (S1, S2, or S3) maintaining local state + write log + vector clock."""

    def __init__(self, replica_idx: int, num_replicas: int = 3):
        self.replica_idx = replica_idx  # 0 -> S1, 1 -> S2, 2 -> S3
        self.name = f"S{replica_idx + 1}"
        self.num_replicas = num_replicas
        self.host = "127.0.0.1"
        self.port = 0

        self.vector_clock: List[int] = [0] * num_replicas
        self.store: Dict[str, Any] = {}
        self.write_log: List[Dict[str, Any]] = []  # list of {write_id, key, value, origin_idx, origin_seq, clock}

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
        self._thread = threading.Thread(target=self._serve_loop, name=f"{self.name}-srv", daemon=True)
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

    def _serve_loop(self) -> None:
        assert self._sock is not None
        while self._running:
            try:
                conn, _ = self._sock.accept()
            except socket.timeout:
                continue
            except OSError:
                break
            threading.Thread(target=self._handle, args=(conn,), daemon=True).start()

    def _handle(self, conn: socket.socket) -> None:
        try:
            buf = bytearray()
            while True:
                chunk = conn.recv(4096)
                if not chunk:
                    break
                buf.extend(chunk)
                if b"\n" in chunk:
                    break
            if not buf:
                return
            req = json.loads(buf.decode("utf-8"))
            cmd = req.get("cmd")

            with self._lock:
                if cmd == "WRITE":
                    self.vector_clock[self.replica_idx] += 1
                    seq = self.vector_clock[self.replica_idx]
                    uid = f"{self.name}:{seq}"
                    entry = {
                        "uid": uid,
                        "write_id": req.get("write_id", uid),
                        "key": req["key"],
                        "value": req["value"],
                        "origin_idx": self.replica_idx,
                        "origin_seq": seq,
                        "clock": list(self.vector_clock),
                    }
                    self.store[req["key"]] = req["value"]
                    self.write_log.append(entry)
                    resp = {"status": "ACK", "clock": list(self.vector_clock), "entry": entry}

                elif cmd == "GET_CLOCK":
                    resp = {"status": "OK", "clock": list(self.vector_clock)}

                elif cmd == "READ":
                    key = req["key"]
                    resp = {
                        "status": "OK",
                        "key": key,
                        "value": self.store.get(key),
                        "clock": list(self.vector_clock),
                    }

                elif cmd == "FETCH_WRITES":
                    # Return all writes that target replica (with target_clock) is missing
                    target_clock: List[int] = req["target_clock"]
                    missing = [
                        w for w in self.write_log
                        if w["origin_seq"] > target_clock[w["origin_idx"]]
                    ]
                    resp = {"status": "OK", "writes": missing, "clock": list(self.vector_clock)}

                elif cmd == "APPLY_WRITES":
                    writes: List[Dict[str, Any]] = sorted(
                        req["writes"], key=lambda x: (sum(x["clock"]), x["origin_idx"], x["origin_seq"])
                    )
                    existing_uids = {w["uid"] for w in self.write_log}
                    applied = 0
                    for w in writes:
                        if w["uid"] not in existing_uids:
                            self.store[w["key"]] = w["value"]
                            self.write_log.append(w)
                            self.vector_clock = vec_max(self.vector_clock, w["clock"])
                            existing_uids.add(w["uid"])
                            applied += 1
                    resp = {"status": "OK", "applied": applied, "clock": list(self.vector_clock)}
                else:
                    resp = {"status": "ERROR", "error": f"Unknown cmd {cmd}"}

            conn.sendall((json.dumps(resp) + "\n").encode("utf-8"))
        except OSError:
            pass
        finally:
            conn.close()


class ClientSessionProxy:
    """
    Session Proxy enforcing Client-Centric Consistency Guarantees:
      - Read-Your-Writes (RYW): target replica clock >= V_write
      - Monotonic Reads (MR):   target replica clock >= V_read
    """

    def __init__(
        self,
        replicas: Dict[str, Tuple[str, int]],
        logger: Optional[Callable[[str], None]] = None,
    ):
        self.replicas = replicas  # {"S1": (host, port), ...}
        self.logger = logger or print
        self.num_replicas = len(replicas)
        self.v_write: List[int] = [0] * self.num_replicas
        self.v_read: List[int] = [0] * self.num_replicas
        self._write_counter = 0
        self._read_counter = 0

    def write(self, target_replica: str, key: str, value: Any) -> Dict[str, Any]:
        self._write_counter += 1
        wid = f"W{self._write_counter}"
        self.logger(f"[CLIENT] Write {wid} ({key} = '{value}') -> Sent to Server {target_replica}")
        host, port = self.replicas[target_replica]
        resp = tcp_rpc(host, port, {"cmd": "WRITE", "write_id": wid, "key": key, "value": value})
        new_clock = resp["clock"]
        self.v_write = vec_max(self.v_write, new_clock)
        self.logger(f"[{target_replica}] Write ACK | Client V_write updated to {fmt_vec(self.v_write)}")
        return resp

    def read(
        self,
        target_replica: str,
        key: str,
        enforce_ryw: bool = True,
        enforce_mr: bool = True,
    ) -> Tuple[Any, bool]:
        """
        Execute a client read routed to target_replica.
        Returns (value, repaired_from_stale).
        """
        self._read_counter += 1
        rid = f"R{self._read_counter}"
        host, port = self.replicas[target_replica]

        clk_resp = tcp_rpc(host, port, {"cmd": "GET_CLOCK"})
        replica_clock = clk_resp["clock"]
        self.logger(f"[SYSTEM] Routing Client Read {rid} to Server {target_replica}... {target_replica} Clock = {fmt_vec(replica_clock)}")

        # Compute required vector dependency
        required = [0] * self.num_replicas
        if enforce_ryw:
            required = vec_max(required, self.v_write)
        if enforce_mr:
            required = vec_max(required, self.v_read)

        repaired = False
        if not vec_gte(replica_clock, required):
            repaired = True
            if enforce_ryw and not vec_gte(replica_clock, self.v_write):
                self.logger(
                    f"[PROXY] Validation Failed! {target_replica} Clock {fmt_vec(replica_clock).replace(' ', '')} "
                    f"< Client V_write {fmt_vec(self.v_write).replace(' ', '')}"
                )
            elif enforce_mr and not vec_gte(replica_clock, self.v_read):
                self.logger(
                    f"[PROXY] Validation Failed! {target_replica} Clock {fmt_vec(replica_clock).replace(' ', '')} "
                    f"< Client V_read {fmt_vec(self.v_read).replace(' ', '')}"
                )

            # Fetch missing write sets from up-to-date peer replicas
            collected_writes: List[Dict[str, Any]] = []
            seen_uids = set()
            for peer_name, (phost, pport) in self.replicas.items():
                if peer_name == target_replica:
                    continue
                fetch = tcp_rpc(phost, pport, {"cmd": "FETCH_WRITES", "target_clock": replica_clock})
                missing = fetch.get("writes", [])
                new_missing = [w for w in missing if w["uid"] not in seen_uids]
                if new_missing:
                    wids = ", ".join(w["write_id"] for w in new_missing)
                    self.logger(
                        f"[PROXY] Fetching missing Write Set {wids} from {peer_name} -> Applying to {target_replica}..."
                    )
                    for w in new_missing:
                        collected_writes.append(w)
                        seen_uids.add(w["uid"])

            if collected_writes:
                apply_resp = tcp_rpc(host, port, {"cmd": "APPLY_WRITES", "writes": collected_writes})
                replica_clock = apply_resp["clock"]

        read_resp = tcp_rpc(host, port, {"cmd": "READ", "key": key})
        val = read_resp["value"]
        final_clock = read_resp["clock"]
        self.v_read = vec_max(self.v_read, final_clock)

        self.logger(f"[{target_replica}] State Updated to {fmt_vec(final_clock)} | Read {rid} Executed -> Returns '{val}'")
        if enforce_ryw and repaired and vec_gte(final_clock, self.v_write):
            self.logger("[CLIENT] Read-Your-Writes Guarantee Preserved!")
        elif enforce_mr and repaired and vec_gte(final_clock, self.v_read):
            self.logger("[CLIENT] Monotonic Reads Guarantee Preserved!")

        return val, repaired
