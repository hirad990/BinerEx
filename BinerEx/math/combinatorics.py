"""combinatorics mathematics tools."""
import math
def permutations(n,r=None): return math.perm(n,r) if r is not None else math.factorial(n)
def combinations(n,r): return math.comb(n,r)
def factorial(n): return math.factorial(n)
def binomial_row(n): return [math.comb(n,k) for k in range(n+1)]
