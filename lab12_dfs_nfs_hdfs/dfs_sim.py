"""
Lab 12 - Distributed File System (NFS / HDFS Protocol) Simulator
Distributed Systems (Tanenbaum & Van Steen, 2nd Ed. - Ch. 11)

Architecture:
  - DFSMetadataServer (TCP Socket Server):
      * VFS Lookup Table & Opaque File Handle generation (0xXXXXXX)
      * NFS-style RPCs: LOOKUP, GETATTR, READ, WRITE
      * HDFS Master: Slices files into fixed-size chunks, stores 2x replicas across
        3 DataNode directories (DataNode_1, DataNode_2, DataNode_3), and automatically
        re-replicates under-replicated chunks when a DataNode fails!
  - NFSClient (CLIENT_1, CLIENT_2, CLIENT_3):
      * Local client cache with Close-to-Open consistency & mtime TTL attribute validation.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import socket
import threading
import time
from typing import Any, Callable, Dict, List, Optional, Tuple


def tcp_rpc(host: str, port: int, msg: Dict[str, Any], timeout: float = 2.0) -> Dict[str, Any]:
    with socket.create_connection((host, port), timeout=timeout) as s:
        s.settimeout(timeout)
        s.sendall((json.dumps(msg) + "\n").encode("utf-8"))
        buf = bytearray()
        while True:
            chunk = s.recv(16384)
            if not chunk:
                break
            buf.extend(chunk)
            if b"\n" in chunk:
                break
    return json.loads(buf.decode("utf-8"))


class DFSMetadataServer:
    """Combined NFS VFS/Metadata RPC Server & HDFS 2x Chunk Master over TCP Sockets."""

    def __init__(
        self,
        storage_root: str,
        chunk_size: int = 32,
        replication_factor: int = 2,
        logger: Optional[Callable[[str], None]] = None,
    ):
        self.storage_root = storage_root
        self.chunk_size = chunk_size
        self.replication_factor = replication_factor
        self.logger = logger or print
        self.host = "127.0.0.1"
        self.port = 0

        self.datanodes = ["DataNode_1", "DataNode_2", "DataNode_3"]
        self.alive_datanodes: Dict[str, bool] = {dn: True for dn in self.datanodes}
        for dn in self.datanodes:
            os.makedirs(os.path.join(self.storage_root, dn), exist_ok=True)

        # VFS Tables
        self.path_to_fh: Dict[str, str] = {}
        self.fh_metadata: Dict[str, Dict[str, Any]] = {}  # fh -> {path, mtime, size, chunk_ids}
        self.chunk_locations: Dict[int, List[str]] = {}  # chunk_id -> [DataNode_x, ...]
        self._next_chunk_id = 101
        self._logical_mtime = 17000000

        self._lock = threading.Lock()
        self._sock: Optional[socket.socket] = None
        self._running = False
        self._thread: Optional[threading.Thread] = None

    def _chunk_path(self, datanode: str, chunk_id: int) -> str:
        return os.path.join(self.storage_root, datanode, f"chunk_{chunk_id}.blk")

    @staticmethod
    def _make_fh(path: str) -> str:
        h = hashlib.sha1(path.encode("utf-8")).hexdigest()[:6].upper()
        return f"0x{h}"

    def _write_chunks_hdfs(self, data: bytes) -> List[int]:
        """Slice data into HDFS chunks and replicate 2x across healthy DataNodes."""
        healthy = [dn for dn in self.datanodes if self.alive_datanodes[dn]]
        if len(healthy) < self.replication_factor:
            raise RuntimeError("Insufficient healthy DataNodes for replication")

        chunks = [data[i : i + self.chunk_size] for i in range(0, max(1, len(data)), self.chunk_size)]
        chunk_ids: List[int] = []
        for idx, blk in enumerate(chunks):
            cid = self._next_chunk_id
            self._next_chunk_id += 1
            # Round-robin placement across healthy DataNodes
            chosen = [healthy[(idx + r) % len(healthy)] for r in range(self.replication_factor)]
            for dn in chosen:
                with open(self._chunk_path(dn, cid), "wb") as f:
                    f.write(blk)
            self.chunk_locations[cid] = chosen
            chunk_ids.append(cid)
        return chunk_ids

    def _read_chunks_hdfs(self, chunk_ids: List[int]) -> bytes:
        out = bytearray()
        for cid in chunk_ids:
            locs = self.chunk_locations.get(cid, [])
            read_ok = False
            for dn in locs:
                if self.alive_datanodes.get(dn) and os.path.exists(self._chunk_path(dn, cid)):
                    with open(self._chunk_path(dn, cid), "rb") as f:
                        out.extend(f.read())
                    read_ok = True
                    break
            if not read_ok:
                raise RuntimeError(f"Chunk {cid} unavailable on all DataNodes!")
        return bytes(out)

    def fail_datanode_and_recover(self, failed_dn: str) -> List[Tuple[int, str]]:
        """Simulate DataNode failure and trigger HDFS Master 2x re-replication recovery."""
        replicated: List[Tuple[int, str]] = []
        with self._lock:
            self.alive_datanodes[failed_dn] = False
            dn_dir = os.path.join(self.storage_root, failed_dn)
            if os.path.exists(dn_dir):
                shutil.rmtree(dn_dir, ignore_errors=True)
            healthy = [dn for dn in self.datanodes if self.alive_datanodes[dn]]

            for cid, locs in list(self.chunk_locations.items()):
                if failed_dn in locs:
                    locs = [dn for dn in locs if dn != failed_dn]
                    self.chunk_locations[cid] = locs
                    if len(locs) < self.replication_factor and locs:
                        src_dn = locs[0]
                        candidates = [dn for dn in healthy if dn not in locs]
                        if candidates:
                            dst_dn = candidates[0]
                            shutil.copyfile(self._chunk_path(src_dn, cid), self._chunk_path(dst_dn, cid))
                            locs.append(dst_dn)
                            self.chunk_locations[cid] = locs
                            self.logger(
                                f"[HDFS_MASTER] {failed_dn} failed! Re-replicating Chunk {cid} "
                                f"from {src_dn} to {dst_dn} (2x restored)."
                            )
                            replicated.append((cid, dst_dn))
        return replicated

    def start(self) -> int:
        self._sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self._sock.bind((self.host, 0))
        self.port = self._sock.getsockname()[1]
        self._sock.listen(16)
        self._sock.settimeout(0.25)
        self._running = True
        self._thread = threading.Thread(target=self._serve_loop, name="DFS-Master", daemon=True)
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
            raw = conn.recv(16384).decode("utf-8").strip()
            if not raw:
                return
            req = json.loads(raw)
            cmd = req.get("cmd")

            with self._lock:
                if cmd == "LOOKUP":
                    path = req["path"]
                    if path not in self.path_to_fh:
                        fh = self._make_fh(path)
                        self.path_to_fh[path] = fh
                        init_data = req.get("initial_content", "").encode("utf-8")
                        cids = self._write_chunks_hdfs(init_data)
                        self.fh_metadata[fh] = {
                            "path": path,
                            "mtime": self._logical_mtime,
                            "size": len(init_data),
                            "chunk_ids": cids,
                        }
                    fh = self.path_to_fh[path]
                    resp = {"status": "OK", "fh": fh, "meta": dict(self.fh_metadata[fh])}

                elif cmd == "GETATTR":
                    fh = req["fh"]
                    meta = self.fh_metadata.get(fh)
                    resp = {"status": "OK", "meta": dict(meta)} if meta else {"status": "ENOENT"}

                elif cmd == "READ":
                    fh = req["fh"]
                    meta = self.fh_metadata.get(fh)
                    if not meta:
                        resp = {"status": "ENOENT"}
                    else:
                        data = self._read_chunks_hdfs(meta["chunk_ids"]).decode("utf-8")
                        resp = {"status": "OK", "content": data, "mtime": meta["mtime"], "chunks": meta["chunk_ids"]}

                elif cmd == "WRITE":
                    fh = req["fh"]
                    meta = self.fh_metadata.get(fh)
                    if not meta:
                        resp = {"status": "ENOENT"}
                    else:
                        data_bytes = req["content"].encode("utf-8")
                        cids = self._write_chunks_hdfs(data_bytes)
                        self._logical_mtime += 50
                        meta["mtime"] = self._logical_mtime
                        meta["size"] = len(data_bytes)
                        meta["chunk_ids"] = cids
                        resp = {"status": "OK", "mtime": meta["mtime"], "chunks": cids}
                else:
                    resp = {"status": "ERROR", "detail": f"Unknown cmd {cmd}"}

            conn.sendall((json.dumps(resp) + "\n").encode("utf-8"))
        except Exception as exc:
            try:
                conn.sendall((json.dumps({"status": "ERROR", "detail": str(exc)}) + "\n").encode("utf-8"))
            except OSError:
                pass
        finally:
            conn.close()


class NFSClient:
    """NFS Client with Close-to-Open Consistency Caching & mtime TTL Attribute Validation."""

    def __init__(
        self,
        client_id: str,
        server_port: int,
        cache_ttl_sec: float = 0.5,
        logger: Optional[Callable[[str], None]] = None,
    ):
        self.client_id = client_id
        self.host = "127.0.0.1"
        self.server_port = server_port
        self.cache_ttl_sec = cache_ttl_sec
        self.logger = logger or print
        # fh -> {"content": str, "mtime": int, "cached_at": float, "dirty": bool}
        self.cache: Dict[str, Dict[str, Any]] = {}

    def lookup(self, path: str, initial_content: str = "") -> str:
        resp = tcp_rpc(
            self.host,
            self.server_port,
            {"cmd": "LOOKUP", "path": path, "initial_content": initial_content},
        )
        fh = resp["fh"]
        self.logger(f"[{self.client_id}] LOOKUP path='{path}' -> Obtained FileHandle {fh}.")
        return fh

    def open_file(self, fh: str) -> str:
        """OPEN fetches attributes & content and caches locally."""
        resp = tcp_rpc(self.host, self.server_port, {"cmd": "READ", "fh": fh})
        self.cache[fh] = {
            "content": resp["content"],
            "mtime": resp["mtime"],
            "cached_at": time.time(),
            "dirty": False,
        }
        self.logger(f"[{self.client_id}] OPEN -> Fetched Attributes (mtime={resp['mtime']}). Cached locally.")
        return resp["content"]

    def read_file(self, fh: str) -> Tuple[str, bool]:
        """
        Read with TTL attribute validation.
        Returns (content, was_invalidated).
        """
        entry = self.cache.get(fh)
        if entry is None:
            return self.open_file(fh), False

        age = time.time() - entry["cached_at"]
        if age < self.cache_ttl_sec:
            self.logger(f"[{self.client_id}] READ -> Cache HIT (within TTL {self.cache_ttl_sec}s).")
            return entry["content"], False

        # TTL expired -> call GETATTR to re-validate mtime
        attr = tcp_rpc(self.host, self.server_port, {"cmd": "GETATTR", "fh": fh})
        srv_mtime = attr["meta"]["mtime"]
        if srv_mtime != entry["mtime"]:
            self.logger(
                f"[{self.client_id}] READ -> TTL expired. Re-validated mtime ({srv_mtime} != {entry['mtime']}). "
                f"Local cache invalidated!"
            )
            fresh = tcp_rpc(self.host, self.server_port, {"cmd": "READ", "fh": fh})
            self.cache[fh] = {
                "content": fresh["content"],
                "mtime": fresh["mtime"],
                "cached_at": time.time(),
                "dirty": False,
            }
            return fresh["content"], True
        else:
            entry["cached_at"] = time.time()
            self.logger(f"[{self.client_id}] READ -> TTL expired, mtime unchanged ({srv_mtime}). Cache refreshed.")
            return entry["content"], False

    def write_and_close(self, fh: str, new_content: str) -> int:
        """Close-to-Open Semantics: buffer write locally, then flush synchronously on CLOSE."""
        self.cache[fh] = {
            "content": new_content,
            "mtime": self.cache.get(fh, {}).get("mtime", 0),
            "cached_at": time.time(),
            "dirty": True,
        }
        resp = tcp_rpc(self.host, self.server_port, {"cmd": "WRITE", "fh": fh, "content": new_content})
        new_mtime = resp["mtime"]
        self.cache[fh]["mtime"] = new_mtime
        self.cache[fh]["dirty"] = False
        self.logger(
            f"[{self.client_id}] WRITE+CLOSE FileHandle {fh} -> Modified server file "
            f"(mtime={new_mtime}, HDFS Chunks={resp['chunks']})."
        )
        return new_mtime
