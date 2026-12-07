from agent_bridge.signature import verify_signature
import hashlib
import hmac
import time


def test_verify_ok():
    secret = "test-secret"
    body = b'{"event":"task.created","id":"1"}'
    ts = str(int(time.time()))
    msg = f"{ts}.".encode() + body
    v1 = hmac.new(secret.encode(), msg, hashlib.sha256).hexdigest()
    header = f"t={ts},v1={v1}"
    r = verify_signature(secret=secret, body=body, signature_header=header)
    assert r.ok


def test_verify_bad():
    r = verify_signature(secret="x", body=b"{}", signature_header="t=1,v1=dead")
    assert not r.ok
