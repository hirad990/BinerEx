"""finance mathematics tools."""
def compound_interest(principal,rate,periods,contributions=0):
    if periods<0: raise ValueError("periods cannot be negative")
    if rate==0: return principal+contributions*periods
    return principal*(1+rate)**periods+contributions*(((1+rate)**periods-1)/rate)
def present_value(future_value,rate,periods):
    if 1+rate==0: raise ValueError("invalid rate")
    return future_value/(1+rate)**periods
def simple_interest(principal,rate,time): return principal*(1+rate*time)
