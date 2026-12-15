"""constants mathematics tools."""
import math
PI=math.pi
E=math.e
TAU=math.tau
SQRT2=math.sqrt(2)
GOLDEN_RATIO=(1+math.sqrt(5))/2
def get(name):
    value=globals().get(name.upper())
    if not isinstance(value,(int,float)): raise KeyError(name)
    return value
