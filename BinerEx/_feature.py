"""Shared runtime for BinerEx feature modules."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib, html, json, math, re, secrets, time
from urllib.parse import parse_qsl, urlencode, urlsplit

@dataclass(frozen=True)
class ModuleInfo:
    category: str
    name: str
    @property
    def qualified_name(self):
        return f"{self.category}.{self.name}"

class FeatureTools:
    def __init__(self, category, name):
        self.category, self.name = category, name
        self.info = ModuleInfo(category, name)
    def describe(self):
        return {"category":self.category,"module":self.name,"qualified_name":self.info.qualified_name,"implementation":"generic-adapter","capabilities":["describe","normalize","validate","build"]}
    def normalize(self, value):
        if self.category=="web/frontend":
            if isinstance(value,str): return re.sub(r"\s+"," ",value).strip()
            if isinstance(value,dict): return {str(k).strip().replace("_","-").lower():v for k,v in value.items()}
        if self.category=="web/backend":
            if isinstance(value,dict): return {str(k).strip().replace("_","-").lower():v for k,v in value.items()}
            if isinstance(value,str): return value.strip()
        if self.category=="math":
            result=float(value)
            if not math.isfinite(result): raise ValueError("number must be finite")
            return result
        if self.category=="data":
            json.dumps(value,ensure_ascii=False,allow_nan=False)
            return value
        if self.category in {"security","network"}:
            if not isinstance(value,(str,bytes)): raise TypeError("expected text or bytes")
            return value.strip() if isinstance(value,str) else value
        if self.category=="devtools": return str(value).strip()
        return value
    def validate(self,value):
        if self.category=="web/frontend": return isinstance(value,(str,dict,list,tuple))
        if self.category=="web/backend": return isinstance(value,(str,bytes,dict))
        if self.category=="math":
            try: return math.isfinite(float(value))
            except (TypeError,ValueError,OverflowError): return False
        if self.category=="data":
            try: json.dumps(value,allow_nan=False); return True
            except (TypeError,ValueError): return False
        if self.category in {"security","network"}: return isinstance(value,(str,bytes))
        return value is not None
    def build(self,value=None,**options):
        name=self.name
        if self.category=="web/frontend":
            text="" if value is None else str(value)
            if name in {"html","components","widgets","dialogs","notifications","navigation","links","icons","images","inputs","tables","snippets"}:
                tag=options.get("tag",{"html":"div","components":"section","widgets":"section","dialogs":"dialog","notifications":"div","navigation":"nav","links":"a","icons":"span","images":"img","inputs":"input","tables":"table","snippets":"code"}.get(name,"div"))
                if not re.fullmatch(r"[A-Za-z][A-Za-z0-9:-]*",tag): raise ValueError("invalid HTML tag")
                attrs=options.get("attrs",{})
                rendered=" ".join(f'{html.escape(str(k),quote=True)}="{html.escape(str(v),quote=True)}"' for k,v in attrs.items() if v is not None and not str(k).lower().startswith("on"))
                suffix=(" "+rendered) if rendered else ""
                if tag in {"img","input","br","hr","meta","link","source"}: return f"<{tag}{suffix} />"
                return f"<{tag}{suffix}>{html.escape(text)}</{tag}>"
            if name in {"css","styles","themes","layouts","breakpoints","responsive"}:
                selector=options.get("selector",".bx-component")
                body=";".join(f"{str(k).replace('_','-')}:{v}" for k,v in options.get("declarations",{}).items())
                return f"{selector}{{{body}}}"
            if name in {"data","json","serialization","state","storage","spa"}:
                return json.dumps(value,ensure_ascii=False,separators=(",",":"),default=str)
            if name in {"urls","assets","versioning","prefetch"}:
                url=str(value or "")
                if "version" in options: url+=("&" if "?" in url else "?")+urlencode({"v":options["version"]})
                return url
            if name=="csp":
                directives=options.get("directives",{"default-src":["'self'"]})
                return "; ".join(f"{key} {' '.join(values)}" for key,values in directives.items())
            return {"feature":name,"value":value,**options}
        if self.category=="web/backend":
            if name in {"api","endpoints","responses","http"}: return {"status":int(options.get("status",200)),"headers":dict(options.get("headers",{})),"body":value}
            if name in {"routing","urls"}: return {"path":str(options.get("path","/")),"method":str(options.get("method","GET")).upper(),"handler":value}
            if name in {"configuration","settings"}: return dict(value or {},**options)
            if name in {"jobs","tasks","workers"}: return {"id":options.get("id",secrets.token_hex(8)),"payload":value,"status":"queued"}
            if name in {"health","monitoring"}: return {"status":"ok","component":name,"details":value or {}}
            return {"module":name,"payload":value,**options}
        if self.category=="math":
            x=float(value or 0)
            if name=="arithmetic": return {"absolute":abs(x),"square":x*x,"sqrt":math.sqrt(x) if x>=0 else None}
            if name=="algebra":
                a,b=options.get("a",1),options.get("b",0)
                return None if a==0 else -b/a
            if name in {"calculus","differentiation"}:
                fn=options.get("function",lambda z:z*z); h=float(options.get("step",1e-5)); point=float(options.get("x",x))
                return (fn(point+h)-fn(point-h))/(2*h)
            if name=="combinatorics": return math.comb(int(options.get("n",x)),int(options.get("k",0)))
            if name=="complex": return complex(value)
            if name=="constants": return {"pi":math.pi,"e":math.e,"tau":math.tau,"phi":(1+math.sqrt(5))/2}
            if name=="distributions":
                mu=float(options.get("mu",0)); sigma=float(options.get("sigma",1))
                if sigma<=0: raise ValueError("sigma must be positive")
                return math.exp(-((x-mu)**2)/(2*sigma*sigma))/(sigma*math.sqrt(2*math.pi))
            if name=="equations":
                a,b,c=options.get("a",1),options.get("b",0),options.get("c",0)
                if a==0: return [] if b==0 else [-c/b]
                d=b*b-4*a*c
                return [] if d<0 else [(-b-math.sqrt(d))/(2*a),(-b+math.sqrt(d))/(2*a)]
            if name=="finance": return float(options.get("principal",x))*(1+float(options.get("rate",0)))**int(options.get("periods",1))
            if name=="fractions":
                from fractions import Fraction
                return Fraction(str(value)).limit_denominator(int(options.get("max_denominator",10000)))
            if name=="geometry": return math.pi*x*x
            if name=="integration":
                fn=options.get("function",lambda z:z); a=float(options.get("a",0)); b=float(options.get("b",x)); steps=int(options.get("steps",1000))
                if steps<1: raise ValueError("steps must be positive")
                width=(b-a)/steps
                return width*sum(fn(a+(i+.5)*width) for i in range(steps))
            if name=="interpolation":
                x0,x1,y0,y1=map(float,(options.get("x0",0),options.get("x1",1),options.get("y0",0),options.get("y1",1)))
                if x0==x1: raise ValueError("x0 and x1 must differ")
                return y0+(x-x0)*(y1-y0)/(x1-x0)
            if name in {"linear_algebra","matrix"}:
                from .math.matrix import multiply
                return multiply(options.get("a",[[1]]),options.get("b",[[1]]))
            if name=="number_theory":
                n=int(x)
                return {"is_prime":n>=2 and all(n%d for d in range(2,math.isqrt(n)+1)),"digits":len(str(abs(n)))}
            if name=="numerical": return round(x,int(options.get("precision",6)))
            if name=="optimization": return min(options.get("values",[x]))
            if name=="probability": return min(1.0,max(0.0,x))
            if name=="random": return secrets.randbelow(max(1,int(options.get("upper",max(1,x+1)))))
            if name=="regression":
                xs=list(options.get("x",[])); ys=list(options.get("y",[]))
                if len(xs)!=len(ys) or len(xs)<2: raise ValueError("x and y need equal lengths >= 2")
                mx=sum(xs)/len(xs); my=sum(ys)/len(ys); den=sum((a-mx)**2 for a in xs)
                if den==0: raise ValueError("x values must vary")
                slope=sum((a-mx)*(b-my) for a,b in zip(xs,ys))/den
                return {"slope":slope,"intercept":my-slope*mx}
            if name=="sequences": return [x+i*float(options.get("step",1)) for i in range(int(options.get("count",10)))]
            if name=="sets": return set(value if isinstance(value,(list,tuple,set)) else [value])
            if name=="statistics":
                values=list(value if isinstance(value,(list,tuple)) else options.get("values",[]))
                if not values: raise ValueError("values cannot be empty")
                return {"mean":sum(values)/len(values),"min":min(values),"max":max(values)}
            if name=="trigonometry": return {"sin":math.sin(x),"cos":math.cos(x),"tan":math.tan(x)}
            if name=="units": return x*float(options.get("factor",1))
            if name=="vectors": return math.sqrt(sum(float(v)**2 for v in value))
            if name=="transforms": return {"radians":math.radians(x),"degrees":math.degrees(x)}
            return {"finite":math.isfinite(x),"integer":x.is_integer(),"sign":(x>0)-(x<0)}
        if self.category=="data":
            if name in {"json","serialization"}:
                options.setdefault("separators",(",",":"))
                return json.dumps(value,ensure_ascii=False,allow_nan=False,**options)
            if name=="csv":
                import csv,io
                rows=list(value or [])
                if not rows: return ""
                stream=io.StringIO(newline="")
                if isinstance(rows[0],dict):
                    writer=csv.DictWriter(stream,fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)
                else:
                    writer=csv.writer(stream); writer.writerows(rows)
                return stream.getvalue()
            return {"format":name,"value":value}
        if self.category=="security":
            if name in {"hashing","audit"}:
                raw=value.encode() if isinstance(value,str) else bytes(value or b"")
                return hashlib.sha256(raw).hexdigest()
            if name in {"tokens","secrets"}: return secrets.token_urlsafe(int(options.get("length",32)))
            if name in {"redaction","sanitization"}: return re.sub(r"(?i)(password|token|secret)\s*[:=]\s*\S+",r"\1=[REDACTED]",str(value or ""))
            return {"policy":name,"value":value}
        if self.category=="network":
            if name in {"url","client","http","proxy"}:
                parsed=urlsplit(str(value or ""))
                return {"scheme":parsed.scheme,"host":parsed.hostname,"port":parsed.port,"path":parsed.path or "/","query":dict(parse_qsl(parsed.query))}
            if name=="content_types": return {"type":options.get("type","application/octet-stream"),"charset":options.get("charset","utf-8")}
            return {"module":name,"value":value,**options}
        if self.category=="devtools":
            if name in {"metadata","project","packaging"}: return {"name":str(options.get("name",value or "project")),"version":str(options.get("version","0.1.0"))}
            if name in {"benchmarks","profiling"}: return {"started_at":time.perf_counter(),"label":str(value or name)}
            return {"tool":name,"target":value,**options}
        return value

def tools(category,name):
    return FeatureTools(category,name)
