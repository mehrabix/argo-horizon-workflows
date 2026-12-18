"""Put machines into / take them out of maintenance mode

Put machines into / take them out of maintenance mode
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


def main(horizon: horizon, machine_names: list[str], enter: bool = True):
    with HorizonClient(horizon) as h:
        ids = h.machine_ids(machine_names)
        mode = "ENTER_MAINTENANCE_MODE" if enter else "EXIT_MAINTENANCE_MODE"
        return h.post("/inventory/v1/machines/action/set-maintenance-mode", {"machine_ids": ids, "maintenance_mode": mode})
