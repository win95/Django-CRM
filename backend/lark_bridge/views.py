"""HTTP webhook endpoint for BottleCRM → Lark bridge."""

from __future__ import annotations

import json
import logging

from django.db import IntegrityError
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods, require_POST

from lark_bridge.conf import get_settings
from lark_bridge.models import ProcessedEvent
from lark_bridge.signature import verify_signature
from lark_bridge.tasks import process_webhook_event

logger = logging.getLogger(__name__)


@csrf_exempt
@require_POST
def webhook(request: HttpRequest) -> HttpResponse:
    settings = get_settings()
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
        logger.warning("webhook rejected: %s", result.reason)
        return JsonResponse({"detail": result.reason}, status=401)

    try:
        envelope = json.loads(body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return JsonResponse({"detail": "invalid_json"}, status=400)

    event_id = str(envelope.get("id") or "")
    if not event_id:
        event_id = request.headers.get("X-BottleCRM-Delivery") or ""
    if not event_id:
        return JsonResponse({"detail": "missing_event_id"}, status=400)

    try:
        ProcessedEvent.objects.create(
            event_id=event_id,
            event_type=str(envelope.get("event") or ""),
            org_id=str(envelope.get("org_id") or ""),
        )
    except IntegrityError:
        return JsonResponse({"status": "duplicate"}, status=200)

    process_webhook_event.delay(envelope)
    return JsonResponse({"status": "queued"}, status=200)


@require_http_methods(["GET"])
def health(_request: HttpRequest) -> HttpResponse:
    return JsonResponse({"status": "ok"})
