"""Change any desktop pool settings (GET + merge + PUT)

changes is a nested dict that is deep-merged into the pool, e.g. {"session_settings": {"disconnected_session_timeout_minutes": 60}}.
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


def main(horizon: horizon, pool_name: str, changes: dict, dry_run: bool = True):
    with HorizonClient(horizon) as h:
        pid = h.pool_id(pool_name)
        if dry_run:
            return {"dry_run": True, "pool_id": pid, "changes": changes}
        return h.update_pool(pid, changes)
