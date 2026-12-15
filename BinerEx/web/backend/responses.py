"""WSGI response helper."""
import json
from dataclasses import dataclass,field
from http import HTTPStatus
@dataclass
class Response:
    body:bytes|str=b""
    status:int=200
    headers:dict=field(default_factory=dict)
    def __post_init__(self):
        if isinstance(self.body,str): self.body=self.body.encode("utf-8")
        self.headers.setdefault("Content-Type","text/plain; charset=utf-8"); self.headers.setdefault("Content-Length",str(len(self.body)))
    @classmethod
    def json(cls,value,status=200,headers=None): return cls(json.dumps(value,ensure_ascii=False,separators=(",",":")),status,{"Content-Type":"application/json; charset=utf-8",**(headers or {})})
    @classmethod
    def html(cls,value,status=200,headers=None): return cls(value,status,{"Content-Type":"text/html; charset=utf-8",**(headers or {})})
    def wsgi(self,start_response):
        try: phrase=HTTPStatus(self.status).phrase
        except ValueError: phrase="UNKNOWN"
        start_response(f"{self.status} {phrase}",list(self.headers.items()))
        return [self.body]
