"""sequences mathematics tools."""
def arithmetic(start,step,count): return [start+i*step for i in range(count)]
def geometric(start,ratio,count): return [start*ratio**i for i in range(count)]
def fibonacci(count):
    if count<0: raise ValueError("count cannot be negative")
    out=[]; a,b=0,1
    for _ in range(count): out.append(a); a,b=b,a+b
    return out
