"""HMAC-signed cookie-session serialization."""
import base64,hashlib,hmac,json
def dumps(data,secret):
    raw=json.dumps(data,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
    payload=base64.urlsafe_b64encode(raw).decode().rstrip("="); signature=hmac.new(secret.encode(),payload.encode(),hashlib.sha256).hexdigest()
    return payload+"."+signature
def loads(token,secret):
    try:
        payload,signature=token.rsplit(".",1); expected=hmac.new(secret.encode(),payload.encode(),hashlib.sha256).hexdigest()
        if not hmac.compare_digest(signature,expected): return None
        raw=base64.urlsafe_b64decode(payload+"="*((4-len(payload)%4)%4)); value=json.loads(raw.decode("utf-8"))
        return value if isinstance(value,dict) else None
    except (ValueError,TypeError,UnicodeDecodeError,json.JSONDecodeError): return None
