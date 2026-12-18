"""Helpdesk one-click: log off the user's session and restart the machine

action: restart | reset | recover.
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


def main(horizon: horizon, user: str, action: str = "restart", dry_run: bool = True):
    with HorizonClient(horizon) as h:
        sid = h.user_sid(user)
        sessions = h.get_all("/inventory/v1/sessions", build_filter(equals={"user_id": sid}))
        mids = [s["machine_id"] for s in sessions if s.get("machine_id")]
        if dry_run:
            return {"dry_run": True, "sessions": [s["id"] for s in sessions], "machines": mids, "action": action}
        res = {"logoff": h.action_ids("/inventory/v1/sessions/action/logoff", [s["id"] for s in sessions], "session_ids", params={"forced": True})}
        res[action] = h.action_ids(f"/inventory/v1/machines/action/{action}", mids, "machine_ids")
        return res
