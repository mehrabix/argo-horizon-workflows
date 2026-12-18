"""Post text to a Slack / Teams / Mattermost incoming webhook

Post text to a Slack / Teams / Mattermost incoming webhook
"""
from __future__ import annotations


def main(webhook_url: str, text: str):
    import requests
    r = requests.post(webhook_url, json={"text": text}, timeout=30)
    r.raise_for_status()
    return {"status": r.status_code}
