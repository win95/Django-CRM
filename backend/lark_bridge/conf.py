"""Environment-backed settings for the Lark bridge."""

from __future__ import annotations

import os


def _bool(name: str, default: str = "false") -> bool:
    return os.environ.get(name, default).strip().lower() in {"1", "true", "yes", "on"}


class Settings:
    lark_app_id: str
    lark_app_secret: str
    lark_api_base: str
    base_app_token: str
    leads_table_id: str
    opps_table_id: str
    sales_chat_id: str
    webhook_secret: str
    enable_leads: bool
    enable_opps: bool
    enable_notify: bool
    timestamp_skew_seconds: int

    def __init__(self) -> None:
        self.lark_app_id = os.environ.get("LARK_APP_ID", "")
        self.lark_app_secret = os.environ.get("LARK_APP_SECRET", "")
        self.lark_api_base = os.environ.get("LARK_API_BASE", "https://open.larksuite.com").rstrip("/")
        self.base_app_token = os.environ.get("LARK_BASE_APP_TOKEN", "")
        self.leads_table_id = os.environ.get("LARK_LEADS_TABLE_ID", "")
        self.opps_table_id = os.environ.get("LARK_OPPS_TABLE_ID", "")
        self.sales_chat_id = os.environ.get("LARK_SALES_CHAT_ID", "")
        self.webhook_secret = os.environ.get("BOTTLECRM_WEBHOOK_SECRET", "")
        self.enable_leads = _bool("LARK_BRIDGE_ENABLE_LEADS", "true")
        self.enable_opps = _bool("LARK_BRIDGE_ENABLE_OPPS", "true")
        self.enable_notify = _bool("LARK_BRIDGE_ENABLE_NOTIFY", "true")
        self.timestamp_skew_seconds = int(os.environ.get("LARK_BRIDGE_SKEW_SECONDS", "300"))


def get_settings() -> Settings:
    return Settings()
