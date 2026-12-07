"""HTTP client for BottleCRM REST API (agent writes results back)."""

from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request
from typing import Any


class BottleCRMError(RuntimeError):
    def __init__(self, message: str, status: int | None = None, body: str = "") -> None:
        super().__init__(message)
        self.status = status
        self.body = body


class BottleClient:
    def __init__(self, base_url: str, token: str, timeout: int = 30) -> None:
        if not base_url:
            raise BottleCRMError("BOTTLECRM_API_BASE is empty")
        if not token:
            raise BottleCRMError("BOTTLECRM_AGENT_TOKEN is empty")
        self.base_url = base_url.rstrip("/")
        self.token = token
        self.timeout = timeout

    def _request(self, method: str, path: str, payload: dict[str, Any] | None = None) -> Any:
        url = f"{self.base_url}{path}"
        data = None
        headers = {
            "Authorization": f"Bearer {self.token}",
            "Accept": "application/json",
        }
        if payload is not None:
            data = json.dumps(payload).encode("utf-8")
            headers["Content-Type"] = "application/json"
        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                raw = resp.read().decode("utf-8")
                if not raw:
                    return None
                return json.loads(raw)
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", errors="replace")
            raise BottleCRMError(f"HTTP {e.code} {path}", status=e.code, body=body) from e
        except urllib.error.URLError as e:
            raise BottleCRMError(f"network error: {e}") from e

    def get_task(self, task_id: str) -> dict[str, Any]:
        return self._request("GET", f"/api/tasks/{task_id}/")

    def patch_task(self, task_id: str, fields: dict[str, Any]) -> dict[str, Any]:
        return self._request("PATCH", f"/api/tasks/{task_id}/", fields)

    def get_account(self, account_id: str) -> dict[str, Any]:
        return self._request("GET", f"/api/accounts/{account_id}/")

    def get_opportunity(self, opp_id: str) -> dict[str, Any]:
        return self._request("GET", f"/api/opportunities/{opp_id}/")

    def get_lead(self, lead_id: str) -> dict[str, Any]:
        return self._request("GET", f"/api/leads/{lead_id}/")

    def create_comment(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Best-effort note/comment. Endpoint names vary by BottleCRM version."""
        for path in ("/api/comments/", "/api/notes/", "/api/activities/"):
            try:
                return self._request("POST", path, payload)
            except BottleCRMError as e:
                if e.status in (404, 405):
                    continue
                if e.status == 400:
                    continue
                raise
        return {"ok": False, "detail": "no_comment_endpoint"}
