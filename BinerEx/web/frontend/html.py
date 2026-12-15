"""HTML helpers with explicit safe-text and raw-markup APIs."""
import html as _html, re as _re
_VOID={"area","base","br","col","embed","hr","img","input","link","meta","param","source","track","wbr"}
def escape(value): return _html.escape(str(value),quote=True)
def element(tag,content="",*,attrs=None,**attributes):
    if not _re.fullmatch(r"[A-Za-z][A-Za-z0-9:-]*",tag): raise ValueError("invalid HTML tag")
    merged=dict(attrs or {}); merged.update(attributes); rendered=[]
    for key,value in merged.items():
        if value is None or str(key).lower().startswith("on"): continue
        key=str(key).replace("_","-")
        if isinstance(value,bool):
            if value: rendered.append(escape(key))
        else: rendered.append(f'{escape(key)}="{escape(value)}"')
    suffix=(" "+" ".join(rendered)) if rendered else ""
    if tag.lower() in _VOID: return f"<{tag}{suffix} />"
    return f"<{tag}{suffix}>{content}</{tag}>"
def text_element(tag,value="",**attrs): return element(tag,escape(value),**attrs)
def document(title,body,*,lang="en",head=""):
    return "<!doctype html>"+element("html",element("head",element("meta",attrs={"charset":"utf-8"})+element("title",escape(title))+head)+element("body",body),lang=lang)
