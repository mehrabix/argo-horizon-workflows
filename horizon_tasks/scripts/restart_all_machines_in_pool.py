"""Restart all machines of a pool (rolling batches)

Restart all machines of a pool (rolling batches)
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


def main(horizon: horizon, pool_name: str, only_without_sessions: bool = True, dry_run: bool = True):
    with HorizonClient(horizon) as h:
        pid = h.pool_id(pool_name)
        ms = h.get_all("/inventory/v1/machines", build_filter(equals={"desktop_pool_id": pid}))
        if only_without_sessions:
            busy = {s.get("machine_id") for s in h.get_all("/inventory/v1/sessions", build_filter(equals={"desktop_pool_id": pid}))}
            ms = [m for m in ms if m["id"] not in busy]
        if dry_run:
            return {"dry_run": True, "machines": [m.get("name") for m in ms]}
        return {"restarted": len(ms), "result": h.action_ids("/inventory/v1/machines/action/restart", [m["id"] for m in ms], "machine_ids")}
