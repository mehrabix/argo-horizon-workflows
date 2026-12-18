"""Helpdesk view of a user: SID, sessions and assigned machines

Helpdesk view of a user: SID, sessions and assigned machines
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


def main(horizon: horizon, user: str):
    with HorizonClient(horizon) as h:
        sid = h.user_sid(user)
        pools = h.pool_names()
        sessions = h.get_all("/inventory/v1/sessions", build_filter(equals={"user_id": sid}))
        machines = h.get_all("/inventory/v1/machines", build_filter(contains={"user_ids": sid}))
        return {
            "user": user, "sid": sid,
            "sessions": [{"id": s["id"], "pool": pools.get(s.get("desktop_pool_id")), "state": s.get("session_state"),
                          "protocol": s.get("session_protocol"), "started": iso(s.get("start_time")),
                          "machine_id": s.get("machine_id")} for s in sessions],
            "machines": [{"id": m["id"], "name": m.get("name"), "pool": pools.get(m.get("desktop_pool_id")), "state": m.get("state")} for m in machines],
        }
