"""Find every desktop pool a user (or group) is entitled to

Find every desktop pool a user (or group) is entitled to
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


def main(horizon: horizon, user: str):
    with HorizonClient(horizon) as h:
        sid = h.user_sid(user)
        out = []
        for p in h.get_all("/inventory/v1/desktop-pools"):
            try:
                if sid in ent_ids(h.get(f"/entitlements/v1/desktop-pools/{p['id']}")):
                    out.append(p.get("name"))
            except Exception:
                pass
        return {"user": user, "sid": sid, "pools": out}
