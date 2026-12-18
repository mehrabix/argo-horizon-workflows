"""List desktop pools

List desktop pools. Optional filters are combined with AND; custom_filter accepts a raw Horizon filter object.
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


def main(horizon: horizon, name_contains: Optional[str] = None, pool_type: Optional[str] = None, source: Optional[str] = None, enabled: Optional[bool] = None, custom_filter: Optional[dict] = None, max_results: int = 1000):
    with HorizonClient(horizon) as h:
        flt = build_filter(equals={'type': pool_type, 'source': source, 'enabled': enabled}, contains={'name': name_contains}, extra=custom_filter)
        return h.get_all("/inventory/v1/desktop-pools", flt, max_results)
