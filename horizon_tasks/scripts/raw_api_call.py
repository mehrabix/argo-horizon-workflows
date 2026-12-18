"""Call ANY Horizon REST endpoint (escape hatch)

path is relative to /rest, e.g. /inventory/v1/machines. Use list_api_endpoints to discover paths.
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


def main(horizon: horizon, method: str = "GET", path: str = "/inventory/v1/desktop-pools", params: Optional[dict] = None, body: Optional[dict] = None):
    with HorizonClient(horizon) as h:
        return h.request(method.upper(), path, params=params, body=body)
