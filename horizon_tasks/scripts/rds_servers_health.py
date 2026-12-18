"""RDS servers that are not in an available state

RDS servers that are not in an available state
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


def main(horizon: horizon):
    with HorizonClient(horizon) as h:
        return [{"name": r.get("name"), "status": r.get("status"), "farm_id": r.get("farm_id"), "enabled": r.get("enabled")}
                for r in h.get_all("/inventory/v1/rds-servers") if str(r.get("status", "")).upper() not in ("AVAILABLE", "OK", "ONLINE")]
