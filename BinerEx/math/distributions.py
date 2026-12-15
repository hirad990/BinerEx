"""distributions mathematics tools."""
import math
def normal_pdf(x,mu=0,sigma=1):
    if sigma<=0: raise ValueError("sigma must be positive")
    return math.exp(-.5*((x-mu)/sigma)**2)/(sigma*math.sqrt(2*math.pi))
def uniform_pdf(x,a=0,b=1):
    if b<=a: raise ValueError("b must exceed a")
    return 1/(b-a) if a<=x<=b else 0
