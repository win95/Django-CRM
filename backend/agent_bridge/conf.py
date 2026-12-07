"""Environment-backed settings for the agent employee bridge."""

from __future__ import annotations

import os


def _bool(name: str, default: str = "false") -> bool:
    return os.environ.get(name, default).strip().lower() in {"1", "true", "yes", "on"}


class Settings:
    webhook_secret: str
    timestamp_skew_seconds: int
    bottlecrm_api_base: str
    bottlecrm_token: str
    agent_profile_ids: set[str]
    agent_emails: set[str]
    anthropic_api_key: str
    anthropic_model: str
    enabled: bool
    auto_complete: bool
    max_description_chars: int

    def __init__(self) -> None:
        self.webhook_secret = os.environ.get("BOTTLECRM_WEBHOOK_SECRET", "")
        self.timestamp_skew_seconds = int(os.environ.get("AGENT_BRIDGE_SKEW_SECONDS", "300"))
        self.bottlecrm_api_base = os.environ.get("BOTTLECRM_API_BASE", "").rstrip("/")
        self.bottlecrm_token = os.environ.get("BOTTLECRM_AGENT_TOKEN", "") or os.environ.get(
            "BOTTLECRM_TOKEN", ""
        )
        raw_ids = os.environ.get("AGENT_PROFILE_IDS", "")
        self.agent_profile_ids = {x.strip() for x in raw_ids.split(",") if x.strip()}
        raw_emails = os.environ.get("AGENT_EMAILS", "claude-agent@localhost")
        self.agent_emails = {x.strip().lower() for x in raw_emails.split(",") if x.strip()}
        self.anthropic_api_key = os.environ.get("ANTHROPIC_API_KEY", "")
        self.anthropic_model = os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-4-20250514")
        self.enabled = _bool("AGENT_BRIDGE_ENABLED", "true")
        self.auto_complete = _bool("AGENT_BRIDGE_AUTO_COMPLETE", "true")
        self.max_description_chars = int(os.environ.get("AGENT_BRIDGE_MAX_DESC", "8000"))


def get_settings() -> Settings:
    return Settings()
