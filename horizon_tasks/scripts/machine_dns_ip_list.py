"""Machine name / DNS name / IP list (for DNS & CMDB sync)

Machine name / DNS name / IP list (for DNS & CMDB sync)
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
        return [{"name": m.get("name"), "dns_name": m.get("dns_name"), "ip": m.get("ip_address") or m.get("ip_addresses"),
                 "state": m.get("state"), "pool_id": m.get("desktop_pool_id")} for m in h.get_all("/inventory/v1/machines")]
