"""probability mathematics tools."""
def event_probability(favorable,total):
    if total<=0 or favorable<0 or favorable>total: raise ValueError("invalid event counts")
    return favorable/total
def complement(probability):
    if not 0<=probability<=1: raise ValueError("probability must be in [0,1]")
    return 1-probability
def independent(a,b): return a*b
