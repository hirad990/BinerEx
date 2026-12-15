"""calculus mathematics tools."""
def derivative(function,x,step=1e-5): return (function(x+step)-function(x-step))/(2*step)
def second_derivative(function,x,step=1e-4): return (function(x+step)-2*function(x)+function(x-step))/(step*step)
def integrate(function,a,b,steps=1000):
    if steps<1: raise ValueError("steps must be positive")
    width=(b-a)/steps
    return width*sum(function(a+(i+.5)*width) for i in range(steps))
