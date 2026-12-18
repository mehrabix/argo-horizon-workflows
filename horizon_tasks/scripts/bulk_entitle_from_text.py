"""Entitle many users (one per line / comma separated) to a pool

Entitle many users (one per line / comma separated) to a pool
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


def main(horizon: horizon, pool_name: str, users_text: str):
    with HorizonClient(horizon) as h:
        users = [u.strip() for chunk in users_text.splitlines() for u in chunk.split(",") if u.strip()]
        sids, missing = [], []
        for u in users:
            try:
                sids.append(h.user_sid(u))
            except Exception:
                missing.append(u)
        res = h.post("/entitlements/v1/desktop-pools", {"id": h.pool_id(pool_name), "ad_user_or_group_ids": sids}) if sids else None
        return {"entitled": len(sids), "not_found": missing, "result": res}
