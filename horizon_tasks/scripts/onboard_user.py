"""Entitle a new user to a list of pools in one go

Entitle a new user to a list of pools in one go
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


def main(horizon: horizon, user: str, pool_names: list[str]):
    with HorizonClient(horizon) as h:
        sid = h.user_sid(user)
        return {pn: h.post("/entitlements/v1/desktop-pools", {"id": h.pool_id(pn), "ad_user_or_group_ids": [sid]}) for pn in pool_names}
