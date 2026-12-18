"""Test login to the Horizon Connection Server

Test login to the Horizon Connection Server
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
        return {"ok": True, "connection_servers": len(cs), "names": [c.get("name") for c in cs], "versions": sorted({str(c.get("version")) for c in cs})}
