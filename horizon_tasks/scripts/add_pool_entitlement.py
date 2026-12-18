"""Entitle users/groups to a desktop pool

users accepts DOMAIN\\user, user@domain, plain login name or a SID.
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


def main(horizon: horizon, pool_name: str, users: list[str]):
    with HorizonClient(horizon) as h:
        return h.post("/entitlements/v1/desktop-pools", {"id": h.pool_id(pool_name), "ad_user_or_group_ids": h.user_sids(users)})
