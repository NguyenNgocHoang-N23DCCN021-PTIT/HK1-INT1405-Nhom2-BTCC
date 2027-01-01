"""
Lab 07 - Client-Centric Consistency Session Proxy Simulator (Terminal Runner)
Usage:
  python main.py --demo      Run Read-Your-Writes & Monotonic Reads verification scenarios
  python main.py             Interactive terminal proxy simulator
"""

from __future__ import annotations

import argparse
import json
import os
import sys

from proxy_sim import ClientSessionProxy, ReplicaStoreServer, fmt_vec, vec_gte

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

SESSION_DATA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sample_session.json")


def run_demo() -> None:
    with open(SESSION_DATA_PATH, "r", encoding="utf-8") as f:
        cfg = json.load(f)
    ryw = cfg["ryw_scenario"]
    mr = cfg["monotonic_reads_scenario"]
    vchk = cfg["vector_validation_check"]

    print("=" * 78)
    print("  LAB 07: CLIENT-CENTRIC CONSISTENCY SESSION PROXY SIMULATOR")
    print("  Replicas: S1, S2, S3 (TCP Sockets) | Guarantees: Read-Your-Writes & Monotonic Reads")
    print("=" * 78)

    s1 = ReplicaStoreServer(0, 3)
    s2 = ReplicaStoreServer(1, 3)
    s3 = ReplicaStoreServer(2, 3)

    try:
        replicas = {
            "S1": ("127.0.0.1", s1.start()),
            "S2": ("127.0.0.1", s2.start()),
            "S3": ("127.0.0.1", s3.start()),
        }
        proxy = ClientSessionProxy(replicas)

        # Scenario 1: Read-Your-Writes (Loaded from sample_session.json)
        print("\n[SCENARIO 1] Read-Your-Writes Enforcement (Routing to Stale Replica S2)")
        print("-" * 78)
        proxy.write(ryw["write_replica"], ryw["key"], ryw["value"])
        proxy.read(ryw["read_replica"], ryw["key"], enforce_ryw=True, enforce_mr=True)

        # Scenario 2: Monotonic Reads Enforcement
        print("\n[SCENARIO 2] Monotonic Reads Enforcement (Routing to Stale Replica S3)")
        print("-" * 78)
        proxy2 = ClientSessionProxy(replicas, logger=lambda _: None)
        proxy2.write(mr["external_write_replica"], mr["key"], mr["updated_value"])
        print(f"  [EXTERNAL] Another client updated {mr['external_write_replica']}: {mr['key']} = '{mr['updated_value']}' (Clock = (1, 1, 0))")
        proxy.read(mr["external_write_replica"], mr["key"], enforce_ryw=True, enforce_mr=True)
        proxy.read(mr["stale_read_replica"], mr["key"], enforce_ryw=False, enforce_mr=True)

        # Scenario 3: Session Vector Validation Check (Stale vs. Fresh)
        print("\n[SCENARIO 3] Session Vector Validation Check: V_read = " + fmt_vec(vchk["v_read"]))
        print("-" * 78)
        for rep_name, rep_vec in vchk["replicas"].items():
            ok = vec_gte(rep_vec, vchk["v_read"])
            verdict = "FRESH (Serve Directly)" if ok else "STALE (Stall & Fetch Write Set)"
            print(f"  {rep_name} Clock={fmt_vec(rep_vec)} >= V_read={fmt_vec(vchk['v_read'])}? {ok} -> {verdict}")

        print("\n[SUMMARY] Final Session Vectors & Replica Clocks:")
        print("-" * 78)
        print(f"  Client V_write = {fmt_vec(proxy.v_write)} | Client V_read = {fmt_vec(proxy.v_read)}")
        for s in (s1, s2, s3):
            print(f"  Replica {s.name}: Clock={fmt_vec(s.vector_clock)} | Store={s.store}")
    finally:
        for s in (s1, s2, s3):
            s.stop()


def run_interactive() -> None:
    s1, s2, s3 = ReplicaStoreServer(0, 3), ReplicaStoreServer(1, 3), ReplicaStoreServer(2, 3)
    replicas = {
        "S1": ("127.0.0.1", s1.start()),
        "S2": ("127.0.0.1", s2.start()),
        "S3": ("127.0.0.1", s3.start()),
    }
    proxy = ClientSessionProxy(replicas)
    try:
        while True:
            print(f"\n--- Lab 07 Session Proxy (V_write={fmt_vec(proxy.v_write)}, V_read={fmt_vec(proxy.v_read)}) ---")
            print("1. Write Key-Value to Replica (S1/S2/S3)")
            print("2. Read Key from Replica (with RYW + Monotonic Reads Proxy)")
            print("3. Inspect Replica States & Clocks")
            print("4. Run Full Automated Demo")
            print("0. Exit")
            ch = input("Select: ").strip()
            if ch == "0":
                break
            elif ch == "1":
                rep = input("  Target Replica (S1/S2/S3): ").strip().upper()
                key = input("  Key: ").strip()
                val = input("  Value: ").strip()
                if rep in replicas:
                    proxy.write(rep, key, val)
            elif ch == "2":
                rep = input("  Target Replica (S1/S2/S3): ").strip().upper()
                key = input("  Key: ").strip()
                if rep in replicas:
                    proxy.read(rep, key)
            elif ch == "3":
                for s in (s1, s2, s3):
                    print(f"  {s.name}: Clock={fmt_vec(s.vector_clock)} | Store={s.store}")
            elif ch == "4":
                run_demo()
    finally:
        for s in (s1, s2, s3):
            s.stop()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Lab 07: Client-Centric Consistency Session Proxy")
    parser.add_argument("--demo", action="store_true", help="Run automated demo")
    args = parser.parse_args()
    if args.demo:
        run_demo()
    else:
        run_interactive()
