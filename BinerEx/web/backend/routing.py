"""Regex router supporting named path parameters."""
import re
from dataclasses import dataclass
@dataclass(frozen=True)
class Route:
    method:str
    pattern:str
    handler:object
    regex:object
    @classmethod
    def create(cls,method,pattern,handler):
        if not pattern.startswith("/"): raise ValueError("route paths must start with /")
        chunks=[]; cursor=0
        for match in re.finditer(r"\{([A-Za-z_]\w*)(?::([^}]+))?\}",pattern):
            chunks.append(re.escape(pattern[cursor:match.start()]))
            chunks.append(f"(?P<{match.group(1)}>{match.group(2) or '[^/]+'})"); cursor=match.end()
        chunks.append(re.escape(pattern[cursor:]))
        return cls(method.upper(),pattern,handler,re.compile("^"+"".join(chunks)+"$"))
class Router:
    def __init__(self): self.routes=[]
    def add(self,method,pattern,handler): self.routes.append(Route.create(method,pattern,handler)); return self
    def get(self,pattern,handler): return self.add("GET",pattern,handler)
    def post(self,pattern,handler): return self.add("POST",pattern,handler)
    def put(self,pattern,handler): return self.add("PUT",pattern,handler)
    def delete(self,pattern,handler): return self.add("DELETE",pattern,handler)
    def match(self,method,path):
        for route in self.routes:
            found=route.regex.fullmatch(path)
            if route.method==method.upper() and found: return route.handler,found.groupdict()
        return None
