"""List pools that have no machines or no entitlements

List pools that have no machines or no entitlements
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
        machines = h.get_all("/inventory/v1/machines")
        used = {m.get("desktop_pool_id") for m in machines}
        no_machines = [p.get("name") for p in pools if p["id"] not in used]
        no_ent = []
        for p in pools:
            try:
                if not ent_ids(h.get(f"/entitlements/v1/desktop-pools/{p['id']}")):
                    no_ent.append(p.get("name"))
            except Exception:
                pass
        return {"pools_without_machines": no_machines, "pools_without_entitlements": no_ent}
