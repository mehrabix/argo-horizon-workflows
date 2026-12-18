"""Delete an application pool

Delete an application pool. dry_run=True (default) only shows what would be deleted.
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


def main(horizon: horizon, app_pool_id: str, dry_run: bool = True):
    with HorizonClient(horizon) as h:
        if dry_run:
            return {"dry_run": True, "would_delete": h.get(f"/inventory/v1/application-pools/{app_pool_id}")}
        return h.delete(f"/inventory/v1/application-pools/{app_pool_id}")
