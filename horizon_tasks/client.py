"""Shared VMware Horizon REST client for the f/Horizon Windmill folder.

Imported by every script as:  from f.Horizon.horizon_client import HorizonClient, build_filter
"""
import json
import time
from datetime import datetime, timezone
from typing import Any, Optional

import requests
import urllib3

PROBLEM_STATES = [
    "PROVISIONING_ERROR", "ERROR", "AGENT_UNREACHABLE", "AGENT_ERR_STARTUP_IN_PROGRESS",
    "AGENT_ERR_DISABLED", "AGENT_ERR_INVALID_IP", "AGENT_ERR_NEED_REBOOT",
    "AGENT_ERR_PROTOCOL_FAILURE", "AGENT_ERR_DOMAIN_FAILURE", "AGENT_CONFIG_ERROR",
    "ALREADY_USED", "UNKNOWN", "CUSTOMIZATION_FAILED", "UNASSIGNED_USER_DISCONNECTED",
]


class HorizonError(Exception):
    def __init__(self, status: int, message: str):
        super().__init__(f"Horizon API error {status}: {message}")
        self.status = status


def ms_now() -> int:
    return int(time.time() * 1000)


def iso(ms: Optional[int]) -> Optional[str]:
    if not ms:
        return None
    return datetime.fromtimestamp(ms / 1000, tz=timezone.utc).isoformat()


def build_filter(equals: Optional[dict] = None, contains: Optional[dict] = None,
                 extra: Optional[dict] = None) -> Optional[dict]:
    """Build a Horizon REST filter object (Equals / Contains joined with And)."""
    parts = []
    for k, v in (equals or {}).items():
        if v is not None:
            parts.append({"type": "Equals", "name": k, "value": v})
    for k, v in (contains or {}).items():
        if v is not None:
            parts.append({"type": "Contains", "name": k, "value": v})
    if extra:
        parts.append(extra)
    if not parts:
        return None
    return parts[0] if len(parts) == 1 else {"type": "And", "filters": parts}


def deep_merge(base: dict, changes: dict) -> dict:
    out = dict(base)
    for k, v in changes.items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = deep_merge(out[k], v)
        else:
            out[k] = v
    return out


def ent_ids(resp: Any) -> list:
    """Normalise the different shapes an entitlement response can have into a list of SIDs."""
    if resp is None:
        return []
    if isinstance(resp, dict):
        resp = resp.get("ad_user_or_group_ids", resp.get("entitlements", []))
    out = []
    for x in resp or []:
        if isinstance(x, str):
            out.append(x)
        elif isinstance(x, dict):
            v = x.get("id") or x.get("ad_user_or_group_id")
            if v:
                out.append(v)
    return out


class HorizonClient:
    def __init__(self, cfg: dict):
        base = cfg["url"].rstrip("/")
        if not base.startswith("http"):
            base = "https://" + base
        self.base = base
        self.cfg = cfg
        self.verify = cfg.get("verify_ssl", True)
        if not self.verify:
            urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
        self.s = requests.Session()
        self.s.verify = self.verify
        self.access: Optional[str] = None
        self.refresh_token: Optional[str] = None
        self._pool_cache: dict = {}
        self._user_cache: dict = {}

    # ---- session handling -------------------------------------------------
    def __enter__(self):
        self.login()
        return self

    def __exit__(self, *exc):
        self.logout()

    def login(self):
        r = self.s.post(f"{self.base}/rest/login", json={
            "domain": self.cfg.get("domain", ""),
            "username": self.cfg["username"],
            "password": self.cfg["password"],
        }, timeout=60)
        self._check(r)
        d = r.json()
        self.access = d["access_token"]
        self.refresh_token = d.get("refresh_token")

    def logout(self):
        if self.refresh_token:
            try:
                self.s.post(f"{self.base}/rest/logout", json={"refresh_token": self.refresh_token}, timeout=30)
            except Exception:
                pass

    def _refresh(self):
        r = self.s.post(f"{self.base}/rest/refresh", json={"refresh_token": self.refresh_token}, timeout=30)
        if r.status_code >= 400:
            self.login()
            return
        self.access = r.json()["access_token"]

    @staticmethod
    def _check(r):
        if r.status_code >= 400:
            raise HorizonError(r.status_code, r.text[:1000])

    # ---- raw requests -----------------------------------------------------
    def request(self, method: str, path: str, params: Optional[dict] = None, body: Any = None, _retry: bool = True):
        params = {k: (str(v).lower() if isinstance(v, bool) else v) for k, v in (params or {}).items() if v is not None}
        r = self.s.request(method, f"{self.base}/rest{path}", params=params, json=body,
                           headers={"Authorization": f"Bearer {self.access}"}, timeout=180)
        if r.status_code == 401 and _retry:
            self._refresh()
            return self.request(method, path, params, body, _retry=False)
        self._check(r)
        if not r.content:
            return None
        try:
            return r.json()
        except ValueError:
            return r.text

    def get(self, path, params=None):
        return self.request("GET", path, params=params)

    def post(self, path, body=None, params=None):
        return self.request("POST", path, params=params, body=body)

    def put(self, path, body=None, params=None):
        return self.request("PUT", path, params=params, body=body)

    def delete(self, path, body=None, params=None):
        return self.request("DELETE", path, params=params, body=body)

    def get_all(self, path: str, flt: Optional[dict] = None, max_results: int = 10000,
                page_size: int = 500, params: Optional[dict] = None):
        """Follow Horizon pagination (page/size) and return one list."""
        out: list = []
        page = 1
        while len(out) < max_results:
            p = dict(params or {})
            p.update({"page": page, "size": page_size})
            if flt:
                p["filter"] = json.dumps(flt)
            data = self.request("GET", path, params=p)
            if not isinstance(data, list):
                return data
            out.extend(data)
            if len(data) < page_size:
                break
            page += 1
        return out[:max_results]

    def action_ids(self, path: str, ids, key: str, params: Optional[dict] = None, extra: Optional[dict] = None):
        """POST a batch of ids to an /action/ endpoint (array body first, {key: ids} object as fallback)."""
        ids = list(ids)
        results = []
        for i in range(0, len(ids), 100):
            chunk = ids[i:i + 100]
            try:
                results.append(self.request("POST", path, params=params, body=chunk))
            except HorizonError as e:
                if e.status not in (400, 415, 422):
                    raise
                body = {key: chunk}
                body.update(extra or {})
                results.append(self.request("POST", path, params=params, body=body))
        return results

    def update_item(self, path: str, changes: dict):
        """GET the object, deep-merge the changes, PUT it back."""
        cur = self.get(path)
        return self.put(path, deep_merge(cur, changes))

    def update_pool(self, pool_id: str, changes: dict):
        return self.update_item(f"/inventory/v1/desktop-pools/{pool_id}", changes)

    # ---- lookups ----------------------------------------------------------
    def pool_id(self, name_or_id: str) -> str:
        if name_or_id in self._pool_cache:
            return self._pool_cache[name_or_id]
        res = self.get_all("/inventory/v1/desktop-pools", build_filter(equals={"name": name_or_id}), 5)
        pid = res[0]["id"] if res else name_or_id
        self._pool_cache[name_or_id] = pid
        return pid

    def pool_ids(self, names) -> list:
        return [self.pool_id(n) for n in names]

    def pool_names(self) -> dict:
        return {p["id"]: p.get("name") for p in self.get_all("/inventory/v1/desktop-pools")}

    def machine_ids(self, names_or_ids) -> list:
        out = []
        for n in names_or_ids:
            res = self.get_all("/inventory/v1/machines", build_filter(equals={"name": n}), 5)
            out.append(res[0]["id"] if res else n)
        return out

    def user_sid(self, user: str) -> str:
        """Resolve DOMAIN\\user, user@domain, user or a raw SID to an AD SID."""
        if user.upper().startswith("S-1-"):
            return user
        if user in self._user_cache:
            return self._user_cache[user]
        domain = None
        login = user
        if "\\" in user:
            domain, login = user.split("\\", 1)
        elif "@" in user:
            login, domain = user.split("@", 1)
        res = self.get_all("/external/v1/ad-users-or-groups", build_filter(equals={"login_name": login}), 20)
        if domain:
            m = [r for r in res if str(r.get("domain", "")).lower().startswith(domain.lower().split(".")[0])]
            res = m or res
        if not res:
            raise HorizonError(404, f"User or group not found in AD: {user}")
        self._user_cache[user] = res[0]["id"]
        return res[0]["id"]

    def user_sids(self, users) -> list:
        return [self.user_sid(u) for u in users]

    def user_label(self, sid: str) -> str:
        key = "label:" + sid
        if key in self._user_cache:
            return self._user_cache[key]
        label = sid
        try:
            res = self.get_all("/external/v1/ad-users-or-groups", build_filter(equals={"id": sid}), 1)
            if res:
                label = f"{res[0].get('domain', '')}\\{res[0].get('login_name', sid)}"
        except Exception:
            pass
        self._user_cache[key] = label
        return label


def main():
    return "Shared Horizon REST client (import only). Use the other scripts in f/Horizon."
