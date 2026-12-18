"""Number of sessions per RDS server

Number of sessions per RDS server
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
        servers = {r["id"]: r.get("name") for r in h.get_all("/inventory/v1/rds-servers")}
        cnt = Counter(servers.get(s.get("machine_id") or s.get("rds_server_id"), "unknown") for s in h.get_all("/inventory/v1/sessions"))
        return [{"rds_server": k, "sessions": v} for k, v in cnt.most_common()]
