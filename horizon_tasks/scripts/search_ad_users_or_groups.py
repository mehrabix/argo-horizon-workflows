"""Search AD users/groups known to Horizon

Search AD users/groups known to Horizon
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


def main(horizon: horizon, name_contains: str, max_results: int = 50):
    with HorizonClient(horizon) as h:
        return h.get_all("/external/v1/ad-users-or-groups", build_filter(contains={"login_name": name_contains}), max_results)
