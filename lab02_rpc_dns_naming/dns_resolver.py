"""
Lab 02 (Part B) - Hierarchical DNS Zone & Iterative / Recursive Resolution Simulator
Distributed Systems (INT1405 - Lecture 02: Communication & Naming)

Supports:
  - Authentic hierarchical DNS zones loaded from dns_zones.json (Root -> vn -> ptithcm.edu.vn -> cs.ptithcm.edu.vn)
  - Resource Record types: A, NS, and CNAME (with canonical alias chasing)
  - Iterative Resolution: client queries each authoritative server in turn following NS referrals
  - Recursive Resolution: local resolver delegates downstream and caches answers (demonstrating cache HIT)
"""

from __future__ import annotations

import json
import os
import time
from typing import Any, Dict, List, Optional, Tuple


def _norm(name: str) -> str:
    n = name.strip().lower()
    return n if n.endswith(".") else n + "."


class DNSZoneServer:
    """Authoritative Name Server hosting a single DNS zone with A, NS, and CNAME records."""

    def __init__(self, zone_name: str, server_name: str, ip: str, records: List[Dict[str, Any]]):
        self.zone_name = _norm(zone_name)
        self.server_name = server_name
        self.ip = ip
        self.records = records

    def query(self, qname: str, qtype: str = "A") -> Dict[str, Any]:
        qn = _norm(qname)
        # 1. Exact record match (A or requested type)
        for r in self.records:
            if _norm(r["name"]) == qn and r["type"] == qtype:
                return {"status": "ANSWER", "record": r, "from": self.server_name}
        # 2. CNAME alias match
        for r in self.records:
            if _norm(r["name"]) == qn and r["type"] == "CNAME":
                return {"status": "CNAME", "record": r, "from": self.server_name}
        # 3. Longest-suffix NS delegation referral
        best_ns = None
        for r in self.records:
            if r["type"] == "NS":
                delegated = _norm(r["name"])
                if qn == delegated or qn.endswith("." + delegated):
                    if best_ns is None or len(delegated) > len(_norm(best_ns["name"])):
                        best_ns = r
        if best_ns is not None:
            glue = next(
                (g for g in self.records if g["type"] == "A" and g["name"].lower() == best_ns["value"].lower()),
                None,
            )
            return {
                "status": "REFERRAL",
                "delegated_zone": _norm(best_ns["name"]),
                "ns_record": best_ns,
                "glue": glue,
                "from": self.server_name,
            }
        return {"status": "NXDOMAIN", "from": self.server_name}


class DNSNameSystem:
    """Simulated multi-zone DNS hierarchy supporting both Iterative and Recursive resolution."""

    def __init__(self, zones_path: Optional[str] = None):
        if zones_path is None:
            zones_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dns_zones.json")
        with open(zones_path, "r", encoding="utf-8") as f:
            raw = json.load(f)
        self.servers: Dict[str, DNSZoneServer] = {}
        for zname, info in raw["zones"].items():
            zn = _norm(zname)
            self.servers[zn] = DNSZoneServer(zn, info["server"], info["ip"], info["records"])
        self.recursive_cache: Dict[str, Dict[str, Any]] = {}

    def resolve_iterative(self, hostname: str) -> Tuple[Optional[str], List[str]]:
        """Client drives iterative queries step-by-step from Root (.) down to authoritative zone."""
        target = _norm(hostname)
        trace: List[str] = [f"[ITERATIVE] Client resolving '{target}' (A record):"]
        current_zone = "."
        hops = 0

        while hops < 12:
            hops += 1
            srv = self.servers[current_zone]
            res = srv.query(target, "A")
            if res["status"] == "REFERRAL":
                ns = res["ns_record"]
                glue_ip = res["glue"]["value"] if res["glue"] else "?"
                trace.append(
                    f"  Step {hops}: Client -> {srv.server_name} ({current_zone}) "
                    f"=> REFERRAL NS {ns['value']} ({glue_ip}) for zone '{res['delegated_zone']}'"
                )
                current_zone = res["delegated_zone"]
            elif res["status"] == "CNAME":
                alias_to = _norm(res["record"]["value"])
                trace.append(
                    f"  Step {hops}: Client -> {srv.server_name} ({current_zone}) "
                    f"=> CNAME '{target}' -> '{alias_to}' (chasing canonical name)"
                )
                target = alias_to
                # If alias stays in same zone, query same server next; else restart at root
                if not (target == current_zone or target.endswith("." + current_zone)):
                    current_zone = "."
            elif res["status"] == "ANSWER":
                ip = res["record"]["value"]
                trace.append(
                    f"  Step {hops}: Client -> {srv.server_name} ({current_zone}) "
                    f"=> ANSWER A {target} = {ip} (TTL={res['record']['ttl']}s)"
                )
                return ip, trace
            else:
                trace.append(f"  Step {hops}: {srv.server_name} => NXDOMAIN for '{target}'")
                return None, trace
        return None, trace

    def resolve_recursive(self, hostname: str) -> Tuple[Optional[str], List[str]]:
        """Local Recursive Resolver caches answers with TTL expiration and delegates recursively."""
        qn = _norm(hostname)
        trace: List[str] = [f"[RECURSIVE] Client -> LocalResolver for '{qn}':"]
        cached = self.recursive_cache.get(qn)
        if cached and time.time() < cached["expires_at"]:
            trace.append(
                f"  [CACHE HIT] LocalResolver returns cached A {qn} = {cached['ip']} "
                f"(TTL={cached['ttl']}s, 0 upstream hops!)"
            )
            return cached["ip"], trace

        ip, ttl = self._recurse_zone(".", qn, trace, depth=1)
        if ip:
            self.recursive_cache[qn] = {"ip": ip, "ttl": ttl, "expires_at": time.time() + ttl}
            trace.append(f"  [CACHE STORE] LocalResolver cached '{qn}' -> {ip} (TTL={ttl}s) and replied to Client.")
        return ip, trace

    def _recurse_zone(
        self, zone: str, target: str, trace: List[str], depth: int
    ) -> Tuple[Optional[str], int]:
        srv = self.servers[zone]
        res = srv.query(target, "A")
        indent = "  " * depth
        if res["status"] == "REFERRAL":
            next_zone = res["delegated_zone"]
            trace.append(f"{indent}-> {srv.server_name} delegates '{target}' recursively to {res['ns_record']['value']} ({next_zone})")
            return self._recurse_zone(next_zone, target, trace, depth + 1)
        if res["status"] == "CNAME":
            alias_to = _norm(res["record"]["value"])
            trace.append(f"{indent}-> {srv.server_name} CNAME '{target}' -> '{alias_to}' (resolving canonical target)")
            next_zone = zone if (alias_to == zone or alias_to.endswith("." + zone)) else "."
            return self._recurse_zone(next_zone, alias_to, trace, depth + 1)
        if res["status"] == "ANSWER":
            ip = res["record"]["value"]
            ttl = int(res["record"].get("ttl", 300))
            trace.append(f"{indent}<- {srv.server_name} ANSWER A {target} = {ip} (TTL={ttl}s)")
            return ip, ttl
        trace.append(f"{indent}<- {srv.server_name} NXDOMAIN")
        return None, 0
