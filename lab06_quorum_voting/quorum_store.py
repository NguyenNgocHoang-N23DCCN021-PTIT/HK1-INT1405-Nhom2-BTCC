"""
Lab 06 - Quorum-Based Key-Value Store (Gifford's Voting Rules)
Distributed Systems (INT1405 - Lecture 06: Consistency & Replication)

Implements:
  - Gifford's two overlap inequalities:
      Rule 1 (Read-Write overlap):  N_R + N_W > N
      Rule 2 (Write-Write overlap): N_W > N / 2
  - Weighted Voting generalization (V_R + V_W > V_total and V_W > V_total / 2)
  - Simulated N-replica Key-Value Store supporting Read-Heavy, Balanced, Write-Heavy,
    Invalid (stale-read/split-brain proof), and Crash-Tolerance boundary tests.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple


@dataclass
class QuorumValidationResult:
    n: int
    nr: int
    nw: int
    rule1_rw_ok: bool
    rule2_ww_ok: bool
    valid: bool
    read_fault_tolerance: int
    write_fault_tolerance: int
    reason: str


def validate_gifford_quorum(n: int, nr: int, nw: int) -> QuorumValidationResult:
    """Validate uniform Gifford quorum inequalities N_R + N_W > N and N_W > N / 2."""
    if n <= 0 or nr <= 0 or nw <= 0 or nr > n or nw > n:
        return QuorumValidationResult(
            n=n, nr=nr, nw=nw, rule1_rw_ok=False, rule2_ww_ok=False, valid=False,
            read_fault_tolerance=0, write_fault_tolerance=0,
            reason=f"INVALID bounds: require 1 <= NR, NW <= N (got N={n}, NR={nr}, NW={nw})",
        )
    r1 = (nr + nw) > n
    r2 = nw > (n / 2.0)
    ok = r1 and r2
    r_ft = n - nr
    w_ft = n - nw
    if ok:
        reason = (
            f"VALID | Rule1: {nr}+{nw}={nr+nw}>{n} OK | Rule2: {nw}>{n/2:.1f} OK | "
            f"FaultTol: Read={r_ft}, Write={w_ft}"
        )
    else:
        errs = []
        if not r1:
            errs.append(f"Rule1 FAIL ({nr}+{nw}={nr+nw}<={n}: stale reads)")
        if not r2:
            errs.append(f"Rule2 FAIL ({nw}<={n/2:.1f}: split-brain writes)")
        reason = "INVALID | " + "; ".join(errs)
    return QuorumValidationResult(
        n=n, nr=nr, nw=nw, rule1_rw_ok=r1, rule2_ww_ok=r2, valid=ok,
        read_fault_tolerance=r_ft, write_fault_tolerance=w_ft, reason=reason,
    )


def validate_weighted_quorum(votes: List[int], vr: int, vw: int) -> Tuple[bool, str]:
    """Validate Gifford's weighted voting rules: V_R + V_W > sum(votes) and V_W > sum(votes)/2."""
    total = sum(votes)
    r1 = (vr + vw) > total
    r2 = vw > (total / 2.0)
    if r1 and r2:
        return True, f"VALID Weighted (V={total}, VR={vr}, VW={vw}: {vr+vw}>{total} & {vw}>{total/2:.1f})"
    return False, f"INVALID Weighted (V={total}, VR={vr}, VW={vw})"


class ReplicaNode:
    """In-memory replica storing versioned key-value pairs and alive/crashed state."""

    def __init__(self, node_id: str):
        self.node_id = node_id
        self.alive = True
        self.store: Dict[str, Tuple[Any, int]] = {}  # key -> (value, version)

    def write(self, key: str, value: Any, version: int) -> bool:
        if not self.alive:
            return False
        cur = self.store.get(key)
        if cur is None or version >= cur[1]:
            self.store[key] = (value, version)
        return True

    def read(self, key: str) -> Optional[Tuple[Any, int]]:
        if not self.alive:
            return None
        return self.store.get(key, (None, 0))


class QuorumKVCluster:
    """Simulated N-replica Key-Value Store enforcing (or testing violation of) Gifford Quorums."""

    def __init__(self, n: int, nr: int, nw: int, strict_validation: bool = True):
        self.validation = validate_gifford_quorum(n, nr, nw)
        if strict_validation and not self.validation.valid:
            raise ValueError(self.validation.reason)
        self.n = n
        self.nr = nr
        self.nw = nw
        self.replicas: Dict[str, ReplicaNode] = {f"R{i}": ReplicaNode(f"R{i}") for i in range(1, n + 1)}

    def alive_names(self) -> List[str]:
        return [name for name, node in self.replicas.items() if node.alive]

    def crash_node(self, name: str) -> None:
        self.replicas[name].alive = False

    def recover_node(self, name: str) -> None:
        self.replicas[name].alive = True

    def write(self, key: str, value: Any, subset: Optional[List[str]] = None) -> Dict[str, Any]:
        candidates = subset if subset is not None else self.alive_names()[: self.nw]
        reachable = [name for name in candidates if self.replicas[name].alive]
        if len(reachable) < self.nw:
            return {
                "status": "WRITE_QUORUM_FAILED",
                "acks": len(reachable),
                "required": self.nw,
                "nodes": reachable,
            }
        # Query current max version across write quorum before incrementing
        max_ver = 0
        for name in reachable:
            rec = self.replicas[name].read(key)
            if rec is not None:
                max_ver = max(max_ver, rec[1])
        next_ver = max_ver + 1
        for name in reachable:
            self.replicas[name].write(key, value, next_ver)
        return {
            "status": "COMMITTED",
            "key": key,
            "value": value,
            "version": next_ver,
            "nodes": reachable,
        }

    def read(self, key: str, subset: Optional[List[str]] = None) -> Dict[str, Any]:
        candidates = subset if subset is not None else self.alive_names()[: self.nr]
        responses: List[Tuple[str, Any, int]] = []
        for name in candidates:
            rec = self.replicas[name].read(key)
            if rec is not None:
                responses.append((name, rec[0], rec[1]))
        if len(responses) < self.nr:
            return {
                "status": "READ_QUORUM_FAILED",
                "responses": len(responses),
                "required": self.nr,
                "nodes": [r[0] for r in responses],
            }
        best_node, best_val, best_ver = max(responses, key=lambda x: x[2])
        return {
            "status": "OK",
            "key": key,
            "value": best_val,
            "version": best_ver,
            "winner": best_node,
            "queried": [r[0] for r in responses],
        }
