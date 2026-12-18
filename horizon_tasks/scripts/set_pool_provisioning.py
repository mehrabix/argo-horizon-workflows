"""Enable or disable provisioning for a pool

Enable or disable provisioning for a pool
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


def main(horizon: horizon, pool_name: str, enable: bool = True):
    with HorizonClient(horizon) as h:
        return h.update_pool(h.pool_id(pool_name), {"provisioning_settings": {"enable_provisioning": enable}})
