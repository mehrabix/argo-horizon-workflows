"""Glue between Airflow and the Horizon task modules in horizon_tasks.scripts."""
import importlib
import inspect
import json
import os
import pkgutil
import urllib.request

from horizon_tasks._compat import BaseHook, Variable

DEFAULT_CONN_ID = "horizon_default"


def list_tasks() -> list:
    """All runnable task names (every module in horizon_tasks/scripts)."""
    from horizon_tasks import scripts
    return sorted(m.name for m in pkgutil.iter_modules(scripts.__path__))


def get_cfg(conn_id: str = DEFAULT_CONN_ID) -> dict:
    """Build the config dict the tasks expect from an Airflow Connection.

    Connection (type HTTP or Generic):
      Host     = https://horizon-cs01.example.com
      Login    = service account (without domain)
      Password = its password
      Extra    = {"domain": "CORP", "verify_ssl": true}
    """
    conn = BaseHook.get_connection(conn_id)
    extra = conn.extra_dejson or {}
    host = conn.host or ""
    if not host.startswith("http"):
        host = "https://" + host
    if conn.port:
        host = f"{host}:{conn.port}"
    return {
        "url": host,
        "username": conn.login,
        "password": conn.password,
        "domain": extra.get("domain", ""),
        "verify_ssl": bool(extra.get("verify_ssl", True)),
    }


def run_task(name: str, conn_id: str = DEFAULT_CONN_ID, **kwargs):
    """Run one Horizon task module by name and return its (JSON-serialisable) result."""
    if name not in list_tasks():
        raise ValueError(f"Unknown Horizon task: {name}")
    fn = importlib.import_module(f"horizon_tasks.scripts.{name}").main
    if "horizon" in inspect.signature(fn).parameters:
        kwargs["horizon"] = get_cfg(conn_id)
    return fn(**kwargs)


def notify(text: str) -> None:
    """Post to the webhook stored in the Airflow Variable `horizon_webhook_url` (Slack/Teams/Mattermost)."""
    url = Variable.get("horizon_webhook_url", default=None) if _has_default() else _safe_var()
    if not url:
        return
    req = urllib.request.Request(url, data=json.dumps({"text": text}).encode(),
                                 headers={"Content-Type": "application/json"}, method="POST")
    urllib.request.urlopen(req, timeout=30).read()


def _has_default() -> bool:
    return "default" in inspect.signature(Variable.get).parameters


def _safe_var():
    try:
        return Variable.get("horizon_webhook_url")
    except Exception:
        return None
