"""optimization mathematics tools."""
def golden_section(function,a,b,tolerance=1e-7,iterations=200):
    ratio=(5**.5-1)/2; c=b-ratio*(b-a); d=a+ratio*(b-a)
    for _ in range(iterations):
        if abs(b-a)<tolerance: break
        if function(c)<function(d): b,d=d,c; c=b-ratio*(b-a)
        else: a,c=c,d; d=a+ratio*(b-a)
    return (a+b)/2
def argmin(values):
    if not values: raise ValueError("values cannot be empty")
    return min(range(len(values)),key=values.__getitem__)
