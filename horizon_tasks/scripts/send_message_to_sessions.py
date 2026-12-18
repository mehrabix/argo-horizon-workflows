"""Send a message to specific sessions

message_type: INFO, WARNING or ERROR.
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


def main(horizon: horizon, session_ids: list[str], message: str, message_type: str = "INFO"):
    with HorizonClient(horizon) as h:
        return h.post("/inventory/v1/sessions/action/send-message", {"session_ids": session_ids, "message": message, "message_type": message_type})
