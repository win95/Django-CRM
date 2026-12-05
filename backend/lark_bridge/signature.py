"""Verify BottleCRM signed webhooks (HMAC-SHA256)."""

from __future__ import annotations

import hashlib
import hmac
import time
from dataclasses import dataclass


@dataclass
class SignatureResult:
    ok: bool
    reason: str = ""


def parse_signature_header(header: str) -> tuple[str | None, str | None]:
    """Parse `t=<unix>,v1=<hex>`."""
    ts = None
    v1 = None
    if not header:
        return None, None
    for part in header.split(","):
        part = part.strip()
        if part.startswith("t="):
            ts = part[2:]
        elif part.startswith("v1="):
            v1 = part[3:]
    return ts, v1


def verify_signature(
    *,
    secret: str,
    body: bytes,
    signature_header: str,
    max_skew_seconds: int = 300,
    now: int | None = None,
) -> SignatureResult:
    if not secret:
        return SignatureResult(False, "missing_webhook_secret")
    ts, v1 = parse_signature_header(signature_header)
    if not ts or not v1:
        return SignatureResult(False, "malformed_signature_header")
    try:
        ts_i = int(ts)
    except ValueError:
        return SignatureResult(False, "bad_timestamp")
    now = int(time.time()) if now is None else now
    if abs(now - ts_i) > max_skew_seconds:
        return SignatureResult(False, "timestamp_skew")

    message = f"{ts}.".encode("utf-8") + body
    expected = hmac.new(secret.encode("utf-8"), message, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, v1):
        return SignatureResult(False, "bad_signature")
    return SignatureResult(True)
