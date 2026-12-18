"""Recover (repair)  machines by name or ID

Recover (repair)  machines by name or ID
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


def main(horizon: horizon, machine_names: list[str], dry_run: bool = False):
    with HorizonClient(horizon) as h:
        ids = h.machine_ids(machine_names)
        if dry_run:
            return {"dry_run": True, "machine_ids": ids}
        return h.action_ids("/inventory/v1/machines/action/recover", ids, "machine_ids")
