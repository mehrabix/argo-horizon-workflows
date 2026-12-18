"""Error events of the last N hours grouped by type

Error events of the last N hours grouped by type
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


def main(horizon: horizon, hours: float = 24):
    with HorizonClient(horizon) as h:
        since = ms_now() - int(hours * 3600 * 1000)
        tf = {"type": "Between", "name": "time", "fromValue": since, "toValue": ms_now()}
        ev = h.get_all("/monitor/v1/events", build_filter(equals={"severity": "ERROR"}, extra=tf), 5000)
        return {"count": len(ev), "by_type": dict(Counter(e.get("event_type") for e in ev)), "latest": ev[:20]}
