"""vectors mathematics tools."""
import math
def add(a,b):
    if len(a)!=len(b): raise ValueError("vector lengths differ")
    return [x+y for x,y in zip(a,b)]
def subtract(a,b):
    if len(a)!=len(b): raise ValueError("vector lengths differ")
    return [x-y for x,y in zip(a,b)]
def dot(a,b):
    if len(a)!=len(b): raise ValueError("vector lengths differ")
    return sum(x*y for x,y in zip(a,b))
def magnitude(vector): return math.sqrt(sum(x*x for x in vector))
