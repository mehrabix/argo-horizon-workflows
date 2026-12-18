"""List sessions with optional filters

List sessions with optional filters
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


def main(horizon: horizon, pool_name: Optional[str] = None, user: Optional[str] = None, session_state: Optional[str] = None, protocol: Optional[str] = None, session_type: Optional[str] = None, custom_filter: Optional[dict] = None, max_results: int = 5000):
    with HorizonClient(horizon) as h:
        eq = {"session_state": session_state, "session_protocol": protocol, "session_type": session_type}
        if pool_name:
            eq["desktop_pool_id"] = h.pool_id(pool_name)
        if user:
            eq["user_id"] = h.user_sid(user)
        return h.get_all("/inventory/v1/sessions", build_filter(equals=eq, extra=custom_filter), max_results)
