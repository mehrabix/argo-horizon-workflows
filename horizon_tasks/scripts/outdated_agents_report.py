"""List machines whose Horizon Agent is older than a target version

List machines whose Horizon Agent is older than a target version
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


def main(horizon: horizon, target_version: str):
    with HorizonClient(horizon) as h:
        def vt(v):
            out = []
            for p in str(v).replace("-", ".").split("."):
                out.append(int(p) if p.isdigit() else 0)
            return tuple(out)
        t = vt(target_version)
        old = [m for m in h.get_all("/inventory/v1/machines") if m.get("agent_version") and vt(m["agent_version"]) < t]
        return {"target": target_version, "count": len(old), "machines": [{"name": m.get("name"), "agent_version": m.get("agent_version"), "state": m.get("state")} for m in old]}
