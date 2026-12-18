"""Push a new golden image (snapshot) to an instant-clone pool

Use list_base_vms and list_base_snapshots to find parent_vm_id / snapshot_id. logoff_policy: FORCE_LOGOFF or WAIT_FOR_LOGOFF.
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


def main(horizon: horizon, pool_name: str, parent_vm_id: str, snapshot_id: str, start_time_ms: Optional[int] = None, logoff_policy: str = "WAIT_FOR_LOGOFF", stop_on_first_error: bool = True):
    with HorizonClient(horizon) as h:
        body = {"parent_vm_id": parent_vm_id, "snapshot_id": snapshot_id,
                "logoff_policy": logoff_policy, "stop_on_first_error": stop_on_first_error}
        if start_time_ms:
            body["start_time"] = start_time_ms
        return h.post(f"/inventory/v1/desktop-pools/{h.pool_id(pool_name)}/action/schedule-push-image", body)
