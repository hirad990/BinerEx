"""fractions mathematics tools."""
from fractions import Fraction
def make(numerator,denominator=1): return Fraction(numerator,denominator)
def add(a,b): return Fraction(a)+Fraction(b)
def multiply(a,b): return Fraction(a)*Fraction(b)
def simplify(value): return Fraction(value)
