"""algebra mathematics tools."""
def solve_linear(a,b):
    if a==0: raise ValueError("a cannot be zero")
    return -b/a
def solve_quadratic(a,b,c):
    import math
    if a==0: return [solve_linear(b,c)]
    d=b*b-4*a*c
    if d<0: return []
    root=math.sqrt(d)
    return [(-b-root)/(2*a),(-b+root)/(2*a)]
def evaluate_polynomial(coefficients,x):
    result=0
    for coefficient in coefficients: result=result*x+coefficient
    return result
