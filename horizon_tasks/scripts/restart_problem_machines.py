"""Restart every machine that is in an error state

Restart every machine that is in an error state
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


def main(horizon: horizon, pool_name: Optional[str] = None, dry_run: bool = True):
    with HorizonClient(horizon) as h:
        flt = build_filter(equals={"desktop_pool_id": h.pool_id(pool_name)}) if pool_name else None
        bad = [m for m in h.get_all("/inventory/v1/machines", flt) if m.get("state") in PROBLEM_STATES]
        if dry_run:
            return {"dry_run": True, "machines": [m.get("name") for m in bad]}
        return {"restarted": [m.get("name") for m in bad], "result": h.action_ids("/inventory/v1/machines/action/restart", [m["id"] for m in bad], "machine_ids")}
