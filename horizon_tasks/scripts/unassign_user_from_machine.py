"""Remove the user assignment from a dedicated machine

Remove the user assignment from a dedicated machine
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


def main(horizon: horizon, machine_name: str):
    with HorizonClient(horizon) as h:
        mid = h.machine_ids([machine_name])[0]
        m = h.get(f"/inventory/v1/machines/{mid}")
        return h.put(f"/inventory/v1/machines/{mid}", {**m, "user_ids": []})
