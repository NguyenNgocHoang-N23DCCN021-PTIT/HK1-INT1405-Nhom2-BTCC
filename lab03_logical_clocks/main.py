"""
Lab 03 - Logical Clock Simulator (Terminal Runner)
Usage:
  python main.py --demo           Run scripted rubric trace + concurrent 3-thread simulation
  python main.py --steps 10       Customize events per worker thread
  python main.py                  Interactive menu
"""

from __future__ import annotations

import argparse
import json
import os
import queue
import sys

from simulator import (
    ClockMessage,
    LogicalClockWorker,
    TraceEvent,
    run_simulation,
    vc_concurrent,
    vc_happens_before,
)

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

EVENTS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sample_events.json")


def _load_sample_events():
    with open(EVENTS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def run_deterministic_slide_trace() -> None:
    """Reproduce deterministic causal & concurrent conflict trace from sample_events.json."""
    data = _load_sample_events()
    print("\n[PART A] Deterministic Causality & Conflict Trace (Loaded from sample_events.json)")
    print("-" * 74)
    in_q = {i: queue.Queue() for i in range(3)}
    out_q: "queue.Queue[TraceEvent]" = queue.Queue()
    workers = [LogicalClockWorker(i, 3, in_q, out_q) for i in range(3)]

    for step in data["canonical_events"]:
        act = step["action"]
        if act == "LOCAL":
            workers[step["pid"]].local_event()
        elif act == "SEND":
            workers[step["from"]].send_event(step["to"])
        elif act == "RECV":
            pid = step["pid"]
            workers[pid].recv_event(in_q[pid].get())

    while not out_q.empty():
        print("  " + out_q.get().formatted)


def run_demo(steps: int = 8, seed: int = 42) -> None:
    print("=" * 74)
    print("  LAB 03: LOGICAL CLOCK SIMULATOR (LAMPORT & VECTOR CLOCKS)")
    print("  Architecture: 3 Concurrent Worker Threads (P0, P1, P2) + Message Queues")
    print("=" * 74)

    run_deterministic_slide_trace()

    print(f"\n[PART B] Multi-Threaded Random Event Simulation ({steps} steps/worker, seed={seed})")
    print("-" * 74)
    events, final_clocks = run_simulation(num_steps=steps, seed=seed)
    conflicts = 0
    for ev in events:
        print("  " + ev.formatted)
        if ev.event_type == "CONFLICT":
            conflicts += 1

    print("-" * 74)
    print(f"  Total Logged Events: {len(events)} | Concurrency Conflicts Detected (||): {conflicts}")
    for pid, (lc, vc) in sorted(final_clocks.items()):
        print(f"  Final Register [P{pid}]: Lamport = {lc:2d} | Vector = {vc}")

    # Vector causality & concurrency operator verification (from sample_events.json)
    vecs = _load_sample_events()["causality_vectors"]
    va, vb, vc = vecs["a"], vecs["b"], vecs["c"]
    print("\n[CHECK] Vector Causality & Concurrency Operator (||) Verification:")
    print(f"  VC(a)={va}, VC(b)={vb} -> a -> b? {vc_happens_before(va, vb)}")
    print(f"  VC(a)={va}, VC(c)={vc} -> a || c? {vc_concurrent(va, vc)}")


def run_interactive() -> None:
    while True:
        print("\n--- Lab 03 Logical Clock Simulator Menu ---")
        print("1. Run Full Demo (Canonical Trace + Multi-threaded Simulation)")
        print("2. Custom Multi-threaded Simulation")
        print("3. Compare Two Vector Timestamps (a -> b vs a || b)")
        print("0. Exit")
        ch = input("Select: ").strip()
        if ch == "0":
            break
        elif ch == "1":
            run_demo()
        elif ch == "2":
            steps = int(input("  Steps per worker (e.g. 10): ").strip() or "10")
            seed = int(input("  Random seed (e.g. 42): ").strip() or "42")
            run_demo(steps=steps, seed=seed)
        elif ch == "3":
            v1 = [int(x) for x in input("  Vector A (comma-separated, e.g. 2,1,3): ").split(",")]
            v2 = [int(x) for x in input("  Vector B (comma-separated, e.g. 2,2,2): ").split(",")]
            print(f"  A -> B: {vc_happens_before(v1, v2)}")
            print(f"  B -> A: {vc_happens_before(v2, v1)}")
            print(f"  A || B: {vc_concurrent(v1, v2)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Lab 03: Logical Clock Simulator")
    parser.add_argument("--demo", action="store_true", help="Run automated demo")
    parser.add_argument("--steps", type=int, default=8, help="Steps per worker thread")
    parser.add_argument("--seed", type=int, default=42, help="Random seed")
    args = parser.parse_args()
    if args.demo:
        run_demo(args.steps, args.seed)
    else:
        run_interactive()
