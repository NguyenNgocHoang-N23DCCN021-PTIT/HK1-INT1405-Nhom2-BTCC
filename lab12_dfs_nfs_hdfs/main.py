"""
Lab 12 - Distributed File System (NFS / HDFS Protocol) Simulator (Terminal Runner)
Usage:
  python main.py --demo      Run full NFS Close-to-Open + TTL + HDFS 2x Recovery demo
  python main.py             Interactive CLI menu
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import time

from dfs_sim import DFSMetadataServer, NFSClient

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STORAGE_DIR = os.path.join(BASE_DIR, "datanodes")
SAMPLE_FILES_PATH = os.path.join(BASE_DIR, "sample_files.json")


def run_demo() -> None:
    with open(SAMPLE_FILES_PATH, "r", encoding="utf-8") as f:
        cfg = json.load(f)

    print("=" * 78)
    print("  LAB 12: DISTRIBUTED FILE SYSTEM (NFS / HDFS PROTOCOL) SIMULATOR")
    print("  Features: VFS File Handles, Close-to-Open Caching + TTL, HDFS 2x Recovery")
    print("=" * 78)

    if os.path.exists(STORAGE_DIR):
        shutil.rmtree(STORAGE_DIR, ignore_errors=True)

    server = DFSMetadataServer(
        STORAGE_DIR,
        chunk_size=int(cfg["chunk_size"]),
        replication_factor=int(cfg["replication_factor"]),
    )
    try:
        port = server.start()
        ttl = float(cfg["cache_ttl_sec"])
        c1 = NFSClient("CLIENT_1", port, cache_ttl_sec=ttl)
        c2 = NFSClient("CLIENT_2", port, cache_ttl_sec=ttl)
        c3 = NFSClient("CLIENT_3", port, cache_ttl_sec=ttl)

        print("\n[STEP 1] VFS File Handle Lookup & Initial Local Caching")
        print("-" * 78)
        fh = c1.lookup(cfg["vfs_path"], initial_content=cfg["initial_content"])
        content_v1 = c1.open_file(fh)
        print(f"  [CLIENT_1] Cached Content: {content_v1!r}")
        c1.read_file(fh)  # Immediate Cache HIT within TTL

        print("\n[STEP 2] Concurrent Write by CLIENT_2 & Close-to-Open TTL Invalidation")
        print("-" * 78)
        c2.lookup(cfg["vfs_path"])
        c2.write_and_close(fh, cfg["updated_content"])
        # Wait for CLIENT_1's cache TTL to expire
        time.sleep(ttl + 0.10)
        content_v2, invalidated = c1.read_file(fh)
        print(f"  [CLIENT_1] Fresh Content (invalidated={invalidated}): {content_v2!r}")

        print(f"\n[STEP 3] HDFS 2x Chunk Placement & {cfg['failed_datanode']} Crash Recovery")
        print("-" * 78)
        print(f"  Before Failure Chunk Map: {server.chunk_locations}")
        server.fail_datanode_and_recover(cfg["failed_datanode"])
        print(f"  After Recovery Chunk Map: {server.chunk_locations}")

        c3.lookup(cfg["vfs_path"])
        recovered_content = c3.open_file(fh)
        print(f"  [CLIENT_3] Read Intact File After {cfg['failed_datanode']} Crash: {recovered_content!r}")
    finally:
        server.stop()


def run_interactive() -> None:
    while True:
        print("\n--- Lab 12 Distributed File System (NFS/HDFS) Menu ---")
        print("1. Run Full Automated Demo (VFS + Close-to-Open TTL + HDFS 2x Recovery)")
        print("2. Inspect Simulated DataNode Directories on Disk")
        print("0. Exit")
        ch = input("Select: ").strip()
        if ch == "0":
            break
        elif ch == "1":
            run_demo()
        elif ch == "2":
            if not os.path.exists(STORAGE_DIR):
                print("  No datanodes directory yet. Run option 1 first.")
                continue
            for dn in sorted(os.listdir(STORAGE_DIR)):
                dn_path = os.path.join(STORAGE_DIR, dn)
                if os.path.isdir(dn_path):
                    print(f"  {dn}: {sorted(os.listdir(dn_path))}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Lab 12: Distributed File System (NFS/HDFS) Simulator")
    parser.add_argument("--demo", action="store_true", help="Run automated demo")
    args = parser.parse_args()
    if args.demo:
        run_demo()
    else:
        run_interactive()
