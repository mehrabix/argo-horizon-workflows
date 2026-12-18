"""Query Horizon events

severity: INFO, WARNING, ERROR, AUDIT_SUCCESS, AUDIT_FAIL.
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


def main(horizon: horizon, hours: float = 24, event_type_contains: Optional[str] = None, severity: Optional[str] = None, user: Optional[str] = None, max_results: int = 2000):
    with HorizonClient(horizon) as h:
        since = ms_now() - int(hours * 3600 * 1000)
        tf = {"type": "Between", "name": "time", "fromValue": since, "toValue": ms_now()}
        eq = {"severity": severity}
        if user:
            eq["user_id"] = h.user_sid(user)
        return h.get_all("/monitor/v1/events", build_filter(equals=eq, contains={"event_type": event_type_contains}, extra=tf), max_results)
