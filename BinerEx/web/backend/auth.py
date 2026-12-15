"""HMAC-signed compact tokens; not a JWT implementation."""
import base64,hashlib,hmac,json,time
def sign(payload,secret):
    raw=json.dumps(payload,sort_keys=True,separators=(",",":")).encode()
    body=base64.urlsafe_b64encode(raw).decode().rstrip("=")
    signature=hmac.new(secret.encode(),body.encode(),hashlib.sha256).hexdigest()
    return body+"."+signature
def verify(token,secret):
    try:
        body,signature=token.rsplit(".",1)
        expected=hmac.new(secret.encode(),body.encode(),hashlib.sha256).hexdigest()
        if not hmac.compare_digest(signature,expected): return None
        raw=base64.urlsafe_b64decode(body+"="*((4-len(body)%4)%4)); value=json.loads(raw.decode())
        if not isinstance(value,dict): return None
        if "exp" in value and float(value["exp"])<time.time(): return None
        return value
    except (ValueError,TypeError,UnicodeDecodeError,json.JSONDecodeError): return None
