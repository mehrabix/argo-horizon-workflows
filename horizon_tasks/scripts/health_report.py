"""Overall Horizon health report (flags anything not OK)

Checks Connection Servers, gateways, vCenters, AD domains, event DB and problem machines. Schedule it every 5-15 minutes and alert when healthy=false.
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
        def unhealthy(items):
            ok = {"OK", "ENABLED", "CONNECTED", "UP", "GOOD", "ONLINE"}
            return [i for i in items if str(i.get("status", "OK")).upper() not in ok]

        sections = {}
        for key, path in {
            "connection_servers": "/monitor/v1/connection-servers",
            "gateways": "/monitor/v1/gateways",
            "virtual_centers": "/monitor/v1/virtual-centers",
            "ad_domains": "/monitor/v1/ad-domains",
            "event_database": "/monitor/v1/event-database",
        }.items():
            try:
                data = h.get(path)
                data = data if isinstance(data, list) else [data]
                sections[key] = {"total": len(data), "unhealthy": unhealthy(data)}
            except Exception as e:
                sections[key] = {"error": str(e)}
        machines = h.get_all("/inventory/v1/machines")
        bad = [m for m in machines if m.get("state") in PROBLEM_STATES]
        sections["problem_machines"] = {"total_machines": len(machines), "problem": len(bad), "names": [m.get("name") for m in bad][:100]}
        healthy = all(not s.get("unhealthy") and not s.get("error") for k, s in sections.items() if k != "problem_machines") and not bad
        return {"healthy": healthy, "sections": sections}
