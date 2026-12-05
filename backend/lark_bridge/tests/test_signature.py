import hashlib
import hmac
import time

from lark_bridge.signature import verify_signature


def _sign(secret: str, body: bytes, ts: int) -> str:
    msg = f"{ts}.".encode() + body
    v1 = hmac.new(secret.encode(), msg, hashlib.sha256).hexdigest()
    return f"t={ts},v1={v1}"


def test_ok():
    secret = "test-secret"
    body = b'{"id":"1","event":"lead.created"}'
    ts = int(time.time())
    r = verify_signature(secret=secret, body=body, signature_header=_sign(secret, body, ts), now=ts)
    assert r.ok


def test_bad_sig():
    secret = "test-secret"
    body = b"{}"
    ts = int(time.time())
    r = verify_signature(secret=secret, body=body, signature_header=f"t={ts},v1=deadbeef", now=ts)
    assert not r.ok
    assert r.reason == "bad_signature"


def test_skew():
    secret = "test-secret"
    body = b"{}"
    ts = int(time.time()) - 9999
    r = verify_signature(secret=secret, body=body, signature_header=_sign(secret, body, ts), now=int(time.time()))
    assert not r.ok
    assert r.reason == "timestamp_skew"
