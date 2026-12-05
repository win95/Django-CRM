"""Celery tasks: process verified BottleCRM webhook payloads."""

from __future__ import annotations

import logging
from typing import Any

from celery import shared_task
from django.db import transaction
from django.utils import timezone

from lark_bridge.conf import get_settings
from lark_bridge.lark_client import LarkClient, LarkError
from lark_bridge.mapping import lead_fields, opportunity_fields
from lark_bridge.models import RecordMap

logger = logging.getLogger(__name__)


def _entity_from_event(event: str) -> str | None:
    if event.startswith("lead."):
        return RecordMap.ENTITY_LEAD
    if event.startswith("deal."):
        return RecordMap.ENTITY_OPPORTUNITY
    return None


@shared_task(
    bind=True,
    autoretry_for=(LarkError, ConnectionError, TimeoutError),
    retry_backoff=True,
    retry_kwargs={"max_retries": 5},
    name="lark_bridge.process_webhook_event",
)
def process_webhook_event(self, envelope: dict[str, Any]) -> str:
    """Handle one webhook envelope after signature + dedup.

    envelope shape (BottleCRM Signed JSON):
      id, event, created_at, org_id, data
    """
    settings = get_settings()
    event = str(envelope.get("event") or "")
    org_id = str(envelope.get("org_id") or "")
    data = envelope.get("data") or {}
    if not isinstance(data, dict):
        data = {}

    bottle_id = str(data.get("id") or "")
    entity = _entity_from_event(event)
    if not entity or not bottle_id:
        logger.info("lark_bridge skip event=%s id=%s", event, bottle_id)
        return "skipped"

    is_delete = event.endswith(".deleted")
    is_won = event == "deal.won"
    is_lost = event == "deal.lost"

    client = LarkClient(settings)
    crm_updated = str(data.get("updated_at") or data.get("updated") or "")

    if entity == RecordMap.ENTITY_LEAD and settings.enable_leads:
        if not settings.leads_table_id:
            raise LarkError("LARK_LEADS_TABLE_ID not configured")
        fields = lead_fields(data, active=not is_delete)
        record_id = client.upsert(settings.leads_table_id, bottle_id, fields)
        _save_map(org_id, entity, bottle_id, record_id, crm_updated, active=not is_delete)

    if entity == RecordMap.ENTITY_OPPORTUNITY and settings.enable_opps:
        if not settings.opps_table_id:
            raise LarkError("LARK_OPPS_TABLE_ID not configured")
        fields = opportunity_fields(data, active=not is_delete)
        record_id = client.upsert(settings.opps_table_id, bottle_id, fields)
        _save_map(org_id, entity, bottle_id, record_id, crm_updated, active=not is_delete)

    if settings.enable_notify and (is_won or is_lost) and settings.sales_chat_id:
        try:
            name = str(data.get("name") or bottle_id)
            amount = data.get("amount")
            currency = data.get("currency") or ""
            label = "WON" if is_won else "LOST"
            text = f"[BottleCRM] Deal {label}: {name}"
            if amount is not None:
                text += f" — {amount} {currency}".rstrip()
            client.send_text(settings.sales_chat_id, text)
        except LarkError:
            logger.exception("notify failed for deal %s (upsert kept)", bottle_id)

    return "ok"


def _save_map(
    org_id: str,
    entity: str,
    bottle_id: str,
    lark_record_id: str,
    crm_updated: str,
    *,
    active: bool,
) -> None:
    with transaction.atomic():
        RecordMap.objects.update_or_create(
            org_id=org_id or "default",
            entity_type=entity,
            bottle_id=bottle_id,
            defaults={
                "lark_record_id": lark_record_id,
                "crm_updated_at": crm_updated,
                "active": active,
                "synced_at": timezone.now(),
            },
        )
