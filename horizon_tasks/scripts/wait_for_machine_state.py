"""Poll a machine until it reaches a state (for use inside flows)

Poll a machine until it reaches a state (for use inside flows)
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


def main(horizon: horizon, machine_name: str, wanted_state: str = "AVAILABLE", timeout_seconds: int = 900, poll_seconds: int = 15):
    with HorizonClient(horizon) as h:
        import time
        mid = h.machine_ids([machine_name])[0]
        end = time.time() + timeout_seconds
        state = None
        while time.time() < end:
            state = h.get(f"/inventory/v1/machines/{mid}").get("state")
            if state == wanted_state:
                return {"machine": machine_name, "state": state, "reached": True}
            time.sleep(poll_seconds)
        return {"machine": machine_name, "state": state, "reached": False}
