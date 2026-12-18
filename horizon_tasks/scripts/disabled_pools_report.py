"""List disabled pools and pools with provisioning disabled

List disabled pools and pools with provisioning disabled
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
        pools = h.get_all("/inventory/v1/desktop-pools")
        return {"disabled": [p.get("name") for p in pools if not p.get("enabled", True)],
                "provisioning_disabled": [p.get("name") for p in pools if p.get("provisioning_settings", {}).get("enable_provisioning") is False]}
