"""List every REST endpoint offered by YOUR Connection Server (from its swagger)

Use this to verify the endpoint paths and versions used by these scripts against your Horizon version (also at https://<cs>/rest/swagger-ui.html).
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


def main(horizon: horizon, contains: Optional[str] = None):
    with HorizonClient(horizon) as h:
        spec = h.get("/v2/api-docs")
        paths = spec.get("paths", {}) if isinstance(spec, dict) else {}
        out = [{"path": p, "methods": sorted(m.upper() for m in v)} for p, v in paths.items() if not contains or contains in p]
        return sorted(out, key=lambda x: x["path"])
