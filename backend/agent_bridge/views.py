"""Webhook: BottleCRM task events → AI employee worker."""

from __future__ import annotations

import json
import logging

from django.db import IntegrityError
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods, require_POST

from agent_bridge.conf import get_settings
from agent_bridge.models import AgentJob, ProcessedAgentEvent
from agent_bridge.signature import verify_signature
from agent_bridge.tasks import process_agent_task

logger = logging.getLogger(__name__)

TASK_EVENTS = {
    "task.created",
    "task.updated",
    "tasks.created",
    "tasks.updated",
}


@csrf_exempt
@require_POST
def webhook(request: HttpRequest) -> HttpResponse:
    settings = get_settings()
    if not settings.enabled:
        return JsonResponse({"detail": "agent_bridge_disabled"}, status=503)

    body = request.body or b""
    sig = request.headers.get("X-BottleCRM-Signature") or request.META.get(
        "HTTP_X_BOTTLECRM_SIGNATURE", ""
    )
    result = verify_signature(
        secret=settings.webhook_secret,
        body=body,
        signature_header=sig,
        max_skew_seconds=settings.timestamp_skew_seconds,
    )
    if not result.ok:
        logger.warning("agent webhook rejected: %s", result.reason)
        return JsonResponse({"detail": result.reason}, status=401)

    try:
        envelope = json.loads(body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return JsonResponse({"detail": "invalid_json"}, status=400)

    event = str(envelope.get("event") or "")
    if event and event not in TASK_EVENTS:
        return JsonResponse({"status": "ignored", "event": event}, status=200)

    event_id = str(envelope.get("id") or "")
    if not event_id:
        event_id = request.headers.get("X-BottleCRM-Delivery") or ""
    if not event_id:
        return JsonResponse({"detail": "missing_event_id"}, status=400)

    try:
        ProcessedAgentEvent.objects.create(event_id=event_id, event_type=event)
    except IntegrityError:
        return JsonResponse({"status": "duplicate"}, status=200)

    data = envelope.get("data") or envelope.get("task") or {}
    task_id = str(data.get("id") or envelope.get("task_id") or "")
    job = AgentJob.objects.create(
        task_id=task_id or "unknown",
        event_id=event_id,
        status=AgentJob.Status.QUEUED,
    )
    process_agent_task.delay(envelope, job.id)
    return JsonResponse({"status": "queued", "job_id": job.id}, status=200)


@require_http_methods(["GET"])
def health(_request: HttpRequest) -> HttpResponse:
    s = get_settings()
    return JsonResponse(
        {
            "status": "ok",
            "enabled": s.enabled,
            "has_token": bool(s.bottlecrm_token),
            "has_anthropic": bool(s.anthropic_api_key),
        }
    )
