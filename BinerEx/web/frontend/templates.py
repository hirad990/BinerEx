"""Escaped string-template renderer."""
from string import Template
from html import escape as _escape
def render(source,context=None,*,strict=True):
    values={key:_escape(str(value),quote=True) for key,value in (context or {}).items()}
    template=Template(source)
    return template.substitute(values) if strict else template.safe_substitute(values)
class TemplateEngine:
    def __init__(self,source): self.source=source
    def render(self,**context): return render(self.source,context)
