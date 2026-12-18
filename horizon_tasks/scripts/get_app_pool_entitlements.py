"""Show who is entitled to an application pool

Show who is entitled to an application pool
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


def main(horizon: horizon, app_pool_id: str):
    with HorizonClient(horizon) as h:
        return ent_ids(h.get(f"/entitlements/v1/application-pools/{app_pool_id}"))
