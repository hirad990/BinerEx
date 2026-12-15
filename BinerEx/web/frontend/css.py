"""CSS declaration, rule and minification helpers."""
import re
def declarations(values): return ";".join(f"{str(k).replace('_','-')}:{v}" for k,v in values.items() if v is not None)
def rule(selector,values):
    if not selector or any(ch in selector for ch in "{}"): raise ValueError("invalid CSS selector")
    return f"{selector}{{{declarations(values)}}}"
def media_query(condition,css): return f"@media {condition}{{{css}}}"
def minify(css):
    css=re.sub(r"/\*.*?\*/","",css,flags=re.S); css=re.sub(r"\s+"," ",css)
    return re.sub(r"\s*([{}:;,])\s*",r"\1",css).strip()
