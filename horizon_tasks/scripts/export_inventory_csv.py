"""Export machines / sessions / pools / farms / rds-servers / application-pools to CSV text

Export machines / sessions / pools / farms / rds-servers / application-pools to CSV text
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


def main(horizon: horizon, kind: str = "machines"):
    with HorizonClient(horizon) as h:
        import csv, io
        allowed = {"machines", "sessions", "desktop-pools", "farms", "rds-servers", "application-pools"}
        if kind not in allowed:
            raise ValueError(f"kind must be one of {sorted(allowed)}")
        rows = h.get_all(f"/inventory/v1/{kind}")
        cols = sorted({k for r in rows for k, v in r.items() if not isinstance(v, (dict, list))})
        buf = io.StringIO()
        w = csv.DictWriter(buf, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
        return buf.getvalue()
