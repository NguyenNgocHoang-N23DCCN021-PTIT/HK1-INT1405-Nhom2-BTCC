"""
Lab 03 - Logical Clock Simulator (Lamport & Vector Clocks)
Distributed Systems (Tanenbaum & Van Steen, 2nd Ed. - Ch. 6.2)

Architecture:
  - 3 concurrent worker threads (P0, P1, P2) communicating strictly via
    thread-safe message-passing queues (queue.Queue), with ZERO shared clock state.
  - Each worker maintains private clock registers:
      * Scalar Lamport clock (int)
      * 3-element Vector clock (List[int])
  - Automated Concurrency Conflict Detection using the formal vector concurrency operator (||).
"""

from __future__ import annotations

import queue
import random
import threading
import time
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple


def vc_less_or_equal(v1: List[int], v2: List[int]) -> bool:
    return all(a <= b for a, b in zip(v1, v2))


def vc_happens_before(v1: List[int], v2: List[int]) -> bool:
    """True iff v1 -> v2 (v1 <= v2 and v1 != v2)."""
    return vc_less_or_equal(v1, v2) and any(a < b for a, b in zip(v1, v2))


def vc_concurrent(v1: List[int], v2: List[int]) -> bool:
    """True iff v1 || v2 (neither v1 <= v2 nor v2 <= v1)."""
    return not vc_less_or_equal(v1, v2) and not vc_less_or_equal(v2, v1)


@dataclass
class ClockMessage:
    sender_id: int
    receiver_id: int
    lamport_ts: int
    vector_ts: List[int]
    payload: str


@dataclass
class TraceEvent:
    proc_id: int
    event_type: str  # LOCAL, SEND, RECV, CONFLICT
    lamport: int
    vector: List[int]
    detail: str
    formatted: str


class LogicalClockWorker(threading.Thread):
    """Independent distributed process thread with private Lamport & Vector clock registers."""

    def __init__(
        self,
        proc_id: int,
        num_procs: int,
        in_queues: Dict[int, "queue.Queue[ClockMessage]"],
        output_queue: "queue.Queue[TraceEvent]",
        num_steps: int = 8,
        seed: Optional[int] = None,
        delay_range: Tuple[float, float] = (0.01, 0.04),
    ):
        super().__init__(name=f"P{proc_id}", daemon=True)
        self.proc_id = proc_id
        self.num_procs = num_procs
        self.in_queues = in_queues
        self.output_queue = output_queue
        self.num_steps = num_steps
        self.rng = random.Random(seed)
        self.delay_range = delay_range

        # Private clock registers (NO shared global memory!)
        self.lamport_clock: int = 0
        self.vector_clock: List[int] = [0] * num_procs
        self.conflicts_detected: int = 0

    def local_event(self) -> TraceEvent:
        self.lamport_clock += 1
        self.vector_clock[self.proc_id] += 1
        line = (
            f"[P{self.proc_id}] LOCAL EVENT   | Lamport: {self.lamport_clock} | "
            f"Vector: {self.vector_clock}"
        )
        ev = TraceEvent(self.proc_id, "LOCAL", self.lamport_clock, list(self.vector_clock), "", line)
        self.output_queue.put(ev)
        return ev

    def send_event(self, target_id: int, payload: str = "DATA") -> TraceEvent:
        self.lamport_clock += 1
        self.vector_clock[self.proc_id] += 1
        msg = ClockMessage(
            sender_id=self.proc_id,
            receiver_id=target_id,
            lamport_ts=self.lamport_clock,
            vector_ts=list(self.vector_clock),
            payload=payload,
        )
        self.in_queues[target_id].put(msg)
        line = (
            f"[P{self.proc_id}] SEND MSG to P{target_id}| Lamport: {self.lamport_clock} | "
            f"Vector: {self.vector_clock}"
        )
        ev = TraceEvent(self.proc_id, "SEND", self.lamport_clock, list(self.vector_clock), f"to P{target_id}", line)
        self.output_queue.put(ev)
        return ev

    def recv_event(self, msg: ClockMessage) -> Tuple[TraceEvent, Optional[TraceEvent]]:
        # Check concurrency BEFORE merging incoming vector clock with local vector clock
        pre_local_vc = list(self.vector_clock)
        conflict_ev: Optional[TraceEvent] = None
        if vc_concurrent(pre_local_vc, msg.vector_ts):
            self.conflicts_detected += 1
            v_loc = "[" + ",".join(str(x) for x in pre_local_vc) + "]"
            v_msg = "[" + ",".join(str(x) for x in msg.vector_ts) + "]"
            c_line = (
                f"[P{self.proc_id}] CONFLICT DETECTED with P{msg.sender_id}! "
                f"Vector {v_loc} || {v_msg}"
            )
            conflict_ev = TraceEvent(
                self.proc_id,
                "CONFLICT",
                self.lamport_clock,
                list(pre_local_vc),
                f"P{msg.sender_id} {v_loc} || {v_msg}",
                c_line,
            )

        # Lamport clock update: max(local, received) + 1
        self.lamport_clock = max(self.lamport_clock, msg.lamport_ts) + 1

        # Vector clock component-wise max merge, then increment own entry
        self.vector_clock = [
            max(self.vector_clock[k], msg.vector_ts[k]) for k in range(self.num_procs)
        ]
        self.vector_clock[self.proc_id] += 1

        line = (
            f"[P{self.proc_id}] RECV MSG fr P{msg.sender_id}| Lamport: {self.lamport_clock} | "
            f"Vector: {self.vector_clock}"
        )
        recv_ev = TraceEvent(
            self.proc_id, "RECV", self.lamport_clock, list(self.vector_clock), f"fr P{msg.sender_id}", line
        )
        self.output_queue.put(recv_ev)
        if conflict_ev is not None:
            self.output_queue.put(conflict_ev)
        return recv_ev, conflict_ev

    def run(self) -> None:
        peers = [i for i in range(self.num_procs) if i != self.proc_id]
        for _ in range(self.num_steps):
            time.sleep(self.rng.uniform(*self.delay_range))
            # Check if a message is waiting in our private input queue
            has_msg = not self.in_queues[self.proc_id].empty()
            roll = self.rng.random()

            if has_msg and roll < 0.55:
                try:
                    msg = self.in_queues[self.proc_id].get_nowait()
                    self.recv_event(msg)
                    continue
                except queue.Empty:
                    pass

            if roll < 0.45:
                self.local_event()
            else:
                target = self.rng.choice(peers)
                self.send_event(target)

        # Drain any remaining messages that arrived while running
        time.sleep(0.05)
        while True:
            try:
                msg = self.in_queues[self.proc_id].get_nowait()
                self.recv_event(msg)
            except queue.Empty:
                break


def run_simulation(num_steps: int = 8, seed: int = 42) -> Tuple[List[TraceEvent], Dict[int, Tuple[int, List[int]]]]:
    """Run 3-process concurrent logical clock simulation via message-passing queues."""
    num_procs = 3
    in_queues: Dict[int, "queue.Queue[ClockMessage]"] = {i: queue.Queue() for i in range(num_procs)}
    output_queue: "queue.Queue[TraceEvent]" = queue.Queue()

    workers = [
        LogicalClockWorker(
            proc_id=i,
            num_procs=num_procs,
            in_queues=in_queues,
            output_queue=output_queue,
            num_steps=num_steps,
            seed=seed + i * 17,
        )
        for i in range(num_procs)
    ]

    for w in workers:
        w.start()
    for w in workers:
        w.join()

    events: List[TraceEvent] = []
    while not output_queue.empty():
        events.append(output_queue.get())

    final_clocks = {w.proc_id: (w.lamport_clock, list(w.vector_clock)) for w in workers}
    return events, final_clocks
