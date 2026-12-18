"""Session counts by state / pool / protocol

Session counts by state / pool / protocol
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
        ss = h.get_all("/inventory/v1/sessions")
        pools = h.pool_names()
        return {"total": len(ss), "by_state": dict(Counter(s.get("session_state") for s in ss)),
                "by_protocol": dict(Counter(s.get("session_protocol") for s in ss)),
                "by_pool": dict(Counter(pools.get(s.get("desktop_pool_id"), s.get("desktop_pool_id")) for s in ss)),
                "by_type": dict(Counter(s.get("session_type") for s in ss))}
