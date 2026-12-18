"""Current connected / disconnected session counts (for metrics)

Push the result to Prometheus pushgateway / InfluxDB from a flow to build capacity graphs.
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
        c = Counter(s.get("session_state") for s in h.get_all("/inventory/v1/sessions"))
        return {"connected": c.get("CONNECTED", 0), "disconnected": c.get("DISCONNECTED", 0), "total": sum(c.values()), "timestamp": iso(ms_now())}
