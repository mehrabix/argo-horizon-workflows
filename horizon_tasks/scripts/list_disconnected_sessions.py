"""List disconnected sessions (optionally only those older than N hours)

List disconnected sessions (optionally only those older than N hours)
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


def main(horizon: horizon, min_hours: float = 0, resolve_names: bool = False):
    with HorizonClient(horizon) as h:
        cut = ms_now() - int(min_hours * 3600 * 1000)
        pools = h.pool_names()
        rows = []
        for s in h.get_all("/inventory/v1/sessions", build_filter(equals={"session_state": "DISCONNECTED"})):
            since = s.get("disconnected_time") or s.get("start_time") or 0
            if since <= cut:
                rows.append({"id": s["id"], "user": h.user_label(s["user_id"]) if resolve_names else s.get("user_id"),
                             "pool": pools.get(s.get("desktop_pool_id")), "disconnected_since": iso(since)})
        return rows
