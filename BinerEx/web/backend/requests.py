"""Minimal WSGI request object."""
from dataclasses import dataclass,field
from urllib.parse import parse_qs
@dataclass
class Request:
    method:str="GET"
    path:str="/"
    query:dict=field(default_factory=dict)
    headers:dict=field(default_factory=dict)
    body:bytes=b""
    environ:dict=field(default_factory=dict,repr=False)
    @classmethod
    def from_environ(cls,environ):
        length=int(environ.get("CONTENT_LENGTH") or 0); stream=environ.get("wsgi.input")
        body=stream.read(length) if stream and length else b""
        headers={k[5:].replace("_","-").title():str(v) for k,v in environ.items() if k.startswith("HTTP_")}
        if environ.get("CONTENT_TYPE"): headers["Content-Type"]=environ["CONTENT_TYPE"]
        return cls(str(environ.get("REQUEST_METHOD","GET")).upper(),str(environ.get("PATH_INFO","/")),parse_qs(str(environ.get("QUERY_STRING",""))),headers,body,environ)
    @property
    def json(self):
        import json
        return json.loads(self.body.decode("utf-8")) if self.body else None
    @property
    def query_params(self): return {k:(v[-1] if v else "") for k,v in self.query.items()}
