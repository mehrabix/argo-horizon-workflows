"""List pools that have fewer free machines than a threshold

Schedule it and send the result to Slack/Teams via post_to_webhook when alert=true.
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


def main(horizon: horizon, min_available: int = 2):
    with HorizonClient(horizon) as h:
        pools = h.get_all("/inventory/v1/desktop-pools")
        machines = h.get_all("/inventory/v1/machines")
        low = []
        for p in pools:
            if not p.get("enabled", True):
                continue
            avail = sum(1 for m in machines if m.get("desktop_pool_id") == p["id"] and m.get("state") == "AVAILABLE")
            if avail < min_available:
                low.append({"pool": p.get("name"), "available": avail})
        return {"alert": bool(low), "threshold": min_available, "pools": low}
