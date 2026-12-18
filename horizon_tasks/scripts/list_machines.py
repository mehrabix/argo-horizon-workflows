"""List machines with optional filters

List machines with optional filters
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


def main(horizon: horizon, pool_name: Optional[str] = None, state: Optional[str] = None, name_contains: Optional[str] = None, user: Optional[str] = None, custom_filter: Optional[dict] = None, max_results: int = 5000):
    with HorizonClient(horizon) as h:
        eq = {"state": state}
        ct = {"name": name_contains}
        if pool_name:
            eq["desktop_pool_id"] = h.pool_id(pool_name)
        if user:
            ct["user_ids"] = h.user_sid(user)
        return h.get_all("/inventory/v1/machines", build_filter(equals=eq, contains=ct, extra=custom_filter), max_results)
