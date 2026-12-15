"""linear algebra mathematics tools."""
def dot(a,b):
    if len(a)!=len(b): raise ValueError("vector lengths differ")
    return sum(x*y for x,y in zip(a,b))
def norm(vector): return sum(x*x for x in vector)**.5
def add(a,b):
    if len(a)!=len(b): raise ValueError("vector lengths differ")
    return [x+y for x,y in zip(a,b)]
