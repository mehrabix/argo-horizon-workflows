"""Users with the longest running sessions

Users with the longest running sessions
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


def main(horizon: horizon, top: int = 20):
    with HorizonClient(horizon) as h:
        rows = sorted(h.get_all("/inventory/v1/sessions"), key=lambda s: s.get("start_time") or ms_now())[:top]
        return [{"user": h.user_label(s["user_id"]), "started": iso(s.get("start_time")), "state": s.get("session_state")} for s in rows]
