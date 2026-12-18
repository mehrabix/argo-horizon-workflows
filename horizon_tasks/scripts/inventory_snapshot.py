"""Full inventory snapshot (pools, farms, RDS servers, app pools, machines, sessions)

Store the output in S3 / Ceph / Git from a flow for configuration backup and drift detection.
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
        return {"taken_at": iso(ms_now()),
                "desktop_pools": h.get_all("/inventory/v1/desktop-pools"),
                "farms": h.get_all("/inventory/v1/farms"),
                "rds_servers": h.get_all("/inventory/v1/rds-servers"),
                "application_pools": h.get_all("/inventory/v1/application-pools"),
                "machines": h.get_all("/inventory/v1/machines"),
                "sessions": h.get_all("/inventory/v1/sessions")}
