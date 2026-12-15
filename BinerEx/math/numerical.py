"""numerical mathematics tools."""
def bisection(function,a,b,tolerance=1e-8,iterations=100):
    fa,fb=function(a),function(b)
    if fa*fb>0: raise ValueError("interval must bracket a root")
    for _ in range(iterations):
        mid=(a+b)/2; fm=function(mid)
        if abs(fm)<tolerance or abs(b-a)<tolerance: return mid
        if fa*fm<=0: b,fb=mid,fm
        else: a,fa=mid,fm
    return (a+b)/2
def round_to(value,places=2): return round(value,places)
