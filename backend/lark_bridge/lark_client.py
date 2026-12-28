"""Minimal Lark OpenAPI client for Base + IM (tenant_access_token)."""

from __future__ import annotations

import json
import logging
import time
from typing import Any

import requests

from lark_bridge.conf import Settings, get_settings

logger = logging.getLogger(__name__)


class LarkError(RuntimeError):
    def __init__(self, message: str, *, code: int | None = None, body: Any = None):
        super().__init__(message)
        self.code = code
        self.body = body


class LarkClient:
    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self._token: str | None = None
        self._token_expire_at: float = 0

    def _tenant_token(self) -> str:
        if self._token and time.time() < self._token_expire_at - 60:
            return self._token
        url = f"{self.settings.lark_api_base}/open-apis/auth/v3/tenant_access_token/internal"
        resp = requests.post(
            url,
            json={
                "app_id": self.settings.lark_app_id,
                "app_secret": self.settings.lark_app_secret,
            },
            timeout=30,
        )
        data = resp.json()
        if data.get("code") != 0:
            raise LarkError("tenant_access_token failed", code=data.get("code"), body=data)
        self._token = data["tenant_access_token"]
        self._token_expire_at = time.time() + int(data.get("expire", 7200))
        return self._token

    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self._tenant_token()}",
            "Content-Type": "application/json; charset=utf-8",
        }

    def find_record_id(self, table_id: str, bottle_id: str) -> str | None:
        url = (
            f"{self.settings.lark_api_base}/open-apis/bitable/v1/apps/"
            f"{self.settings.base_app_token}/tables/{table_id}/records/search"
        )
        payload = {
            "filter": {
                "conjunction": "and",
                "conditions": [
                    {
                        "field_name": "BottleCRM_ID",
                        "operator": "is",
                        "value": [bottle_id],
                    }
                ],
            },
            "page_size": 1,
        }
        resp = requests.post(url, headers=self._headers(), json=payload, timeout=30)
        data = resp.json()
        if data.get("code") != 0:
            raise LarkError("bitable search failed", code=data.get("code"), body=data)
        items = (data.get("data") or {}).get("items") or []
        if not items:
            return None
        return items[0].get("record_id")

    def create_record(self, table_id: str, fields: dict[str, Any]) -> str:
        url = (
            f"{self.settings.lark_api_base}/open-apis/bitable/v1/apps/"
            f"{self.settings.base_app_token}/tables/{table_id}/records"
        )
        resp = requests.post(
            url, headers=self._headers(), json={"fields": fields}, timeout=30
        )
        data = resp.json()
        if data.get("code") != 0:
            raise LarkError("bitable create failed", code=data.get("code"), body=data)
        return data["data"]["record"]["record_id"]

    def update_record(self, table_id: str, record_id: str, fields: dict[str, Any]) -> None:
        url = (
            f"{self.settings.lark_api_base}/open-apis/bitable/v1/apps/"
            f"{self.settings.base_app_token}/tables/{table_id}/records/{record_id}"
        )
        resp = requests.put(
            url, headers=self._headers(), json={"fields": fields}, timeout=30
        )
        data = resp.json()
        if data.get("code") != 0:
            raise LarkError("bitable update failed", code=data.get("code"), body=data)

    def upsert(self, table_id: str, bottle_id: str, fields: dict[str, Any]) -> str:
        existing = self.find_record_id(table_id, bottle_id)
        if existing:
            self.update_record(table_id, existing, fields)
            return existing
        return self.create_record(table_id, fields)

    def send_text(self, chat_id: str, text: str) -> None:
        url = f"{self.settings.lark_api_base}/open-apis/im/v1/messages"
        params = {"receive_id_type": "chat_id"}
        body = {
            "receive_id": chat_id,
            "msg_type": "text",
            "content": json.dumps({"text": text}),
        }
        resp = requests.post(url, headers=self._headers(), params=params, json=body, timeout=30)
        data = resp.json()
        if data.get("code") != 0:
            raise LarkError("im message failed", code=data.get("code"), body=data)
