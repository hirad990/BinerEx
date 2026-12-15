"""Form validation and HTML generation."""
import re
from .html import element,escape
def validate_required(data,fields): return {name:"This field is required" for name in fields if not str(data.get(name,"")).strip()}
def validate_email(value): return bool(re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+",str(value or "")))
def validate_length(value,*,minimum=0,maximum=None):
    size=len(str(value or "")); return size>=minimum and (maximum is None or size<=maximum)
def form(fields,*,action="",method="post",submit="Submit"):
    rows=[]
    for item in fields:
        name=item["name"]; label=item.get("label",name.replace("_"," ").title())
        control=element("input",attrs={"name":name,"type":item.get("type","text"),"required":item.get("required",False)})
        rows.append(element("label",escape(label)+control,attrs={"for":name}))
    rows.append(element("button",escape(submit),type="submit"))
    return element("form","".join(rows),action=action,method=method)
