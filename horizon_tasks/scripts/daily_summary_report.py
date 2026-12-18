"""Daily Horizon summary (markdown) - ready for Slack / Teams / email

Chain with post_to_webhook in a flow, schedule it every morning.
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
        cs = h.get("/monitor/v1/connection-servers")
        vcs = h.get("/monitor/v1/virtual-centers")
        pools = h.get_all("/inventory/v1/desktop-pools")
        machines = h.get_all("/inventory/v1/machines")
        sessions = h.get_all("/inventory/v1/sessions")
        ms = Counter(m.get("state") for m in machines)
        ss = Counter(s.get("session_state") for s in sessions)
        bad = [m.get("name") for m in machines if m.get("state") in PROBLEM_STATES]
        md = [f"*VMware Horizon daily summary* - {iso(ms_now())}",
              f"- Connection Servers: {len(cs)} ({', '.join(sorted({str(c.get('status')) for c in cs}))})",
              f"- vCenters: {len(vcs)} ({', '.join(sorted({str(v.get('status')) for v in vcs}))})",
              f"- Desktop pools: {len(pools)} (disabled: {sum(1 for p in pools if not p.get('enabled', True))})",
              f"- Machines: {len(machines)} - " + ", ".join(f"{k}: {v}" for k, v in ms.most_common()),
              f"- Sessions: {len(sessions)} - connected {ss.get('CONNECTED', 0)}, disconnected {ss.get('DISCONNECTED', 0)}",
              f"- Problem machines: {len(bad)}" + (" -> " + ", ".join(bad[:15]) if bad else "")]
        return {"markdown": "\n".join(md), "problem_machines": bad}
