"""Log off a user, unassign machines and remove all entitlements

Log off a user, unassign machines and remove all entitlements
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


def main(horizon: horizon, user: str, dry_run: bool = True):
    with HorizonClient(horizon) as h:
        sid = h.user_sid(user)
        sessions = h.get_all("/inventory/v1/sessions", build_filter(equals={"user_id": sid}))
        machines = h.get_all("/inventory/v1/machines", build_filter(contains={"user_ids": sid}))
        pools = [p for p in h.get_all("/inventory/v1/desktop-pools")
                 if sid in ent_ids(h.get(f"/entitlements/v1/desktop-pools/{p['id']}"))]
        plan = {"sessions": [s["id"] for s in sessions], "machines": [m.get("name") for m in machines], "pools": [p.get("name") for p in pools]}
        if dry_run:
            return {"dry_run": True, "plan": plan}
        res = {"plan": plan}
        res["logoff"] = h.action_ids("/inventory/v1/sessions/action/logoff", plan["sessions"], "session_ids", params={"forced": True})
        for m in machines:
            res.setdefault("unassign", []).append(h.put(f"/inventory/v1/machines/{m['id']}", {**m, "user_ids": [u for u in m.get("user_ids", []) if u != sid]}))
        for p in pools:
            res.setdefault("unentitle", []).append(h.delete("/entitlements/v1/desktop-pools", {"id": p["id"], "ad_user_or_group_ids": [sid]}))
        return res
