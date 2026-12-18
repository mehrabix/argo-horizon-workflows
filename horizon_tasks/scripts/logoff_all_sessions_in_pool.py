"""Log off all sessions of a pool (before maintenance)

Log off all sessions of a pool (before maintenance)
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


def main(horizon: horizon, pool_name: str, forced: bool = False, dry_run: bool = True):
    with HorizonClient(horizon) as h:
        ids = [s["id"] for s in h.get_all("/inventory/v1/sessions", build_filter(equals={"desktop_pool_id": h.pool_id(pool_name)}))]
        if dry_run:
            return {"dry_run": True, "count": len(ids)}
        return {"logged_off": len(ids), "result": h.action_ids("/inventory/v1/sessions/action/logoff", ids, "session_ids", params={"forced": forced})}
