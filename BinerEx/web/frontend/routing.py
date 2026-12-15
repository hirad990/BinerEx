"""URL normalization and named-parameter route matching."""
from urllib.parse import urlsplit
import re
def normalize_path(path):
    clean=urlsplit(str(path)).path or "/"; clean="/"+"/".join(x for x in clean.split("/") if x)
    return clean if clean=="/" else clean.rstrip("/")
def match(pattern,path):
    names=[]; chunks=[]; cursor=0
    for part in re.finditer(r"\{([A-Za-z_]\w*)\}",pattern):
        chunks.append(re.escape(pattern[cursor:part.start()])); chunks.append(f"(?P<{part.group(1)}>[^/]+)"); cursor=part.end()
    chunks.append(re.escape(pattern[cursor:]))
    found=re.fullmatch("".join(chunks),normalize_path(path))
    return found.groupdict() if found else None
