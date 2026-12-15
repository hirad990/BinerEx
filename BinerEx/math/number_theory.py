"""number theory mathematics tools."""
import math
def is_prime(n):
    if n<2: return False
    if n%2==0: return n==2
    return all(n%d for d in range(3,math.isqrt(n)+1,2))
def prime_factors(n):
    n=abs(int(n)); out=[]; divisor=2
    while divisor*divisor<=n:
        while n%divisor==0: out.append(divisor); n//=divisor
        divisor+=1
    if n>1: out.append(n)
    return out
def gcd(a,b): return math.gcd(a,b)
