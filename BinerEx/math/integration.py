"""integration mathematics tools."""
def trapezoid(function,a,b,steps=1000):
    if steps<1: raise ValueError("steps must be positive")
    h=(b-a)/steps
    return h*(function(a)+function(b)+2*sum(function(a+i*h) for i in range(1,steps)))/2
def simpson(function,a,b,steps=100):
    if steps<2 or steps%2: raise ValueError("steps must be a positive even number")
    h=(b-a)/steps
    return h/3*(function(a)+function(b)+4*sum(function(a+i*h) for i in range(1,steps,2))+2*sum(function(a+i*h) for i in range(2,steps,2)))
