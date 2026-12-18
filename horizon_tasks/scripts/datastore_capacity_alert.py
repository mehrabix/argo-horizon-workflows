"""Datastores with less free space than a percentage

Datastores with less free space than a percentage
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


def main(horizon: horizon, vcenter_id: str, host_or_cluster_id: str, min_free_percent: float = 15):
    with HorizonClient(horizon) as h:
        rows = h.get_all("/external/v1/datastores", build_filter(equals={"vcenter_id": vcenter_id, "host_or_cluster_id": host_or_cluster_id}))
        low = []
        for d in rows:
            cap, free = d.get("capacity_mb"), d.get("free_space_mb")
            if cap and free is not None and 100 * free / cap < min_free_percent:
                low.append({"name": d.get("name"), "free_percent": round(100 * free / cap, 1)})
        return {"alert": bool(low), "datastores": low}
