"""Send a message to everyone (or everyone in a pool) - e.g. maintenance notice

Send a message to everyone (or everyone in a pool) - e.g. maintenance notice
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


def main(horizon: horizon, message: str, pool_name: Optional[str] = None, message_type: str = "WARNING", dry_run: bool = True):
    with HorizonClient(horizon) as h:
        flt = build_filter(equals={"desktop_pool_id": h.pool_id(pool_name), "session_state": "CONNECTED"}) if pool_name else build_filter(equals={"session_state": "CONNECTED"})
        ids = [s["id"] for s in h.get_all("/inventory/v1/sessions", flt)]
        if dry_run:
            return {"dry_run": True, "recipients": len(ids)}
        return {"recipients": len(ids), "result": h.post("/inventory/v1/sessions/action/send-message", {"session_ids": ids, "message": message, "message_type": message_type})}
