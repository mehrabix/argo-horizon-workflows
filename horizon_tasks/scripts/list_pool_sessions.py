"""List all sessions of a pool

List all sessions of a pool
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


def main(horizon: horizon, pool_name: str, session_state: Optional[str] = None):
    with HorizonClient(horizon) as h:
        return h.get_all("/inventory/v1/sessions", build_filter(equals={"desktop_pool_id": h.pool_id(pool_name), "session_state": session_state}))
