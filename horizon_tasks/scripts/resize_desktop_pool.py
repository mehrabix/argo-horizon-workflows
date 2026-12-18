"""Change min / max / spare machine counts of an automated pool

Change min / max / spare machine counts of an automated pool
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


def main(horizon: horizon, pool_name: str, max_machines: Optional[int] = None, min_machines: Optional[int] = None, spare_machines: Optional[int] = None):
    with HorizonClient(horizon) as h:
        naming = {}
        if max_machines is not None: naming["max_number_of_machines"] = max_machines
        if min_machines is not None: naming["min_number_of_machines"] = min_machines
        if spare_machines is not None: naming["number_of_spare_machines"] = spare_machines
        if not naming:
            raise ValueError("Give at least one of max_machines / min_machines / spare_machines")
        return h.update_pool(h.pool_id(pool_name), {"pattern_naming_settings": naming})
