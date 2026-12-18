"""Count machines per state, overall and per pool

Count machines per state, overall and per pool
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
        machines = h.get_all("/inventory/v1/machines")
        pools = h.pool_names()
        by_pool = {}
        for m in machines:
            by_pool.setdefault(pools.get(m.get("desktop_pool_id"), m.get("desktop_pool_id")), Counter())[m.get("state")] += 1
        return {"total": len(machines), "overall": dict(Counter(m.get("state") for m in machines)),
                "by_pool": {k: dict(v) for k, v in by_pool.items()}}
