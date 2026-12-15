"""interpolation mathematics tools."""
def linear(x,x0,y0,x1,y1):
    if x0==x1: raise ValueError("x0 and x1 must differ")
    return y0+(x-x0)*(y1-y0)/(x1-x0)
def lagrange(x,points):
    total=0
    for i,(xi,yi) in enumerate(points):
        term=yi
        for j,(xj,_) in enumerate(points):
            if i!=j:
                if xi==xj: raise ValueError("duplicate x coordinates")
                term *= (x-xj)/(xi-xj)
        total += term
    return total
