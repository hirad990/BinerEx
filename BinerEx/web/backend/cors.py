"""CORS policy response-header builder."""
def headers(origin,*,allowed_origins=(),methods=("GET","POST","OPTIONS"),headers_allowed=("Content-Type","Authorization"),credentials=False):
    allowed=set(allowed_origins)
    if origin not in allowed and "*" not in allowed: return {}
    if credentials and "*" in allowed: raise ValueError("credentialed CORS cannot use wildcard origin")
    return {"Access-Control-Allow-Origin":origin if credentials or "*" not in allowed else "*","Access-Control-Allow-Methods":", ".join(methods),"Access-Control-Allow-Headers":", ".join(headers_allowed),"Vary":"Origin",**({"Access-Control-Allow-Credentials":"true"} if credentials else {})}
