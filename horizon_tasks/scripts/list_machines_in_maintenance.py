"""List machines in maintenance mode

List machines in maintenance mode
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
        return [m for m in h.get_all("/inventory/v1/machines") if "MAINTENANCE" in str(m.get("state", "")).upper() or m.get("maintenance_mode") not in (None, "NONE", "")]
