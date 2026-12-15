"""analysis mathematics tools."""
import math
def is_finite(value): return math.isfinite(value)
def sign(value): return (value>0)-(value<0)
def round_significant(value,digits=6):
    if value==0: return 0
    return round(value,digits-int(math.floor(math.log10(abs(value))))-1)
