"""Log off sessions that have been disconnected for more than N hours

Classic cleanup job: schedule nightly with dry_run=False to free licenses and resources.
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


def main(horizon: horizon, hours: float = 8, pool_name: Optional[str] = None, forced: bool = True, dry_run: bool = True):
    with HorizonClient(horizon) as h:
        cut = ms_now() - int(hours * 3600 * 1000)
        eq = {"session_state": "DISCONNECTED"}
        if pool_name:
            eq["desktop_pool_id"] = h.pool_id(pool_name)
        stale = [s for s in h.get_all("/inventory/v1/sessions", build_filter(equals=eq))
                 if (s.get("disconnected_time") or s.get("start_time") or ms_now()) < cut]
        ids = [s["id"] for s in stale]
        if dry_run:
            return {"dry_run": True, "count": len(ids), "session_ids": ids}
        return {"logged_off": len(ids), "result": h.action_ids("/inventory/v1/sessions/action/logoff", ids, "session_ids", params={"forced": forced})}
