"""equations mathematics tools."""
import math
def linear(a,b):
    if a==0: raise ValueError("a cannot be zero")
    return -b/a
def quadratic(a,b,c):
    if a==0: return [linear(b,c)]
    d=b*b-4*a*c
    if d<0: return []
    return [(-b-math.sqrt(d))/(2*a),(-b+math.sqrt(d))/(2*a)]
