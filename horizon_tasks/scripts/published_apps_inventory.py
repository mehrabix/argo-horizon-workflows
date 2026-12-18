"""Inventory of published apps with farm and executable path

Inventory of published apps with farm and executable path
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
        farms = {f["id"]: f.get("name") for f in h.get_all("/inventory/v1/farms")}
        return [{"name": a.get("name"), "display_name": a.get("display_name"), "farm": farms.get(a.get("farm_id")), "enabled": a.get("enabled"), "path": a.get("executable_path")}
                for a in h.get_all("/inventory/v1/application-pools")]
