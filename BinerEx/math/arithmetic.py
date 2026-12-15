"""arithmetic mathematics tools."""
def add(a,b): return a+b
def subtract(a,b): return a-b
def multiply(a,b): return a*b
def divide(a,b):
    if b==0: raise ZeroDivisionError("division by zero")
    return a/b
def gcd(a,b):
    import math
    return math.gcd(int(a),int(b))
