"""Capacity and utilization per desktop pool

Capacity and utilization per desktop pool
"""
from __future__ import annotations
import json
from collections import Counter
from datetime import datetime, timedelta, timezone
from typing import Optional, TypedDict

from horizon_tasks.client import (HorizonClient, HorizonError, PROBLEM_STATES, build_filter,
                                      deep_merge, ent_ids, iso, ms_now)

class horizon(TypedDict):
    url: str
    username: str
    password: str
    domain: str
    verify_ssl: bool


def main(horizon: horizon):
    with HorizonClient(horizon) as h:
        pools = h.get_all("/inventory/v1/desktop-pools")
        machines = h.get_all("/inventory/v1/machines")
        sessions = h.get_all("/inventory/v1/sessions")
        rows = []
        for p in pools:
            ms = [m for m in machines if m.get("desktop_pool_id") == p["id"]]
            ss = [s for s in sessions if s.get("desktop_pool_id") == p["id"]]
            st = Counter(m.get("state") for m in ms)
            rows.append({
                "pool": p.get("name"), "type": p.get("type"), "enabled": p.get("enabled"),
                "machines": len(ms), "available": st.get("AVAILABLE", 0),
                "connected_sessions": sum(1 for s in ss if s.get("session_state") == "CONNECTED"),
                "disconnected_sessions": sum(1 for s in ss if s.get("session_state") == "DISCONNECTED"),
                "problem_machines": sum(1 for m in ms if m.get("state") in PROBLEM_STATES),
                "utilization_pct": round(100 * len(ss) / len(ms), 1) if ms else 0,
            })
        return sorted(rows, key=lambda r: -r["utilization_pct"])
