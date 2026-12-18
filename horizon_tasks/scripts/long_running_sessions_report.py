"""Sessions that have been running longer than N hours

Sessions that have been running longer than N hours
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


def main(horizon: horizon, hours: float = 24, resolve_names: bool = False):
    with HorizonClient(horizon) as h:
        cut = ms_now() - int(hours * 3600 * 1000)
        pools = h.pool_names()
        return [{"id": s["id"], "user": h.user_label(s["user_id"]) if resolve_names else s.get("user_id"), "pool": pools.get(s.get("desktop_pool_id")),
                 "state": s.get("session_state"), "started": iso(s.get("start_time"))}
                for s in h.get_all("/inventory/v1/sessions") if (s.get("start_time") or ms_now()) < cut]
