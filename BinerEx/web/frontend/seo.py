"""SEO metadata helpers."""
from .html import element,escape
def meta(name,content,*,property_=False): return element("meta",attrs={("property" if property_ else "name"):name,"content":content})
def title(value): return element("title",escape(value))
def description(value): return meta("description",value)
def open_graph(values): return "".join(meta(key,value,property_=True) for key,value in values.items())
