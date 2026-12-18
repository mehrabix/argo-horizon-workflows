"""Show who is entitled to a desktop pool

Show who is entitled to a desktop pool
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


def main(horizon: horizon, pool_name: str, resolve_names: bool = True):
    with HorizonClient(horizon) as h:
        ids = ent_ids(h.get(f"/entitlements/v1/desktop-pools/{h.pool_id(pool_name)}"))
        return [{"sid": i, "name": h.user_label(i) if resolve_names else None} for i in ids]
