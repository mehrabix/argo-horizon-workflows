"""Servers and session counts per farm

Servers and session counts per farm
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
        farms = {f["id"]: f.get("name") for f in h.get_all("/inventory/v1/farms")}
        servers = h.get_all("/inventory/v1/rds-servers")
        c = Counter(farms.get(s.get("farm_id"), s.get("farm_id")) for s in servers)
        return [{"farm": k, "rds_servers": v} for k, v in c.items()]
