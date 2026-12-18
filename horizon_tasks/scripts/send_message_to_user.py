"""Send a message to all sessions of one user

Send a message to all sessions of one user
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


def main(horizon: horizon, user: str, message: str, message_type: str = "INFO"):
    with HorizonClient(horizon) as h:
        ids = [s["id"] for s in h.get_all("/inventory/v1/sessions", build_filter(equals={"user_id": h.user_sid(user)}))]
        return h.post("/inventory/v1/sessions/action/send-message", {"session_ids": ids, "message": message, "message_type": message_type})
