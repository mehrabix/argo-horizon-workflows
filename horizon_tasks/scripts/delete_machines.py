"""Delete machines from a pool (optionally from disk)

Delete machines from a pool (optionally from disk)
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


def main(horizon: horizon, machine_names: list[str], delete_from_disk: bool = True, force_logoff: bool = False, dry_run: bool = True):
    with HorizonClient(horizon) as h:
        ids = h.machine_ids(machine_names)
        if dry_run:
            return {"dry_run": True, "machine_ids": ids}
        return h.action_ids("/inventory/v1/machines/action/delete", ids, "machine_ids",
                            params={"delete_from_disk": delete_from_disk, "force_logoff_session": force_logoff},
                            extra={"delete_from_disk": delete_from_disk, "force_logoff_session": force_logoff})
