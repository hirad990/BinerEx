"""complex mathematics tools."""
import cmath
def polar(value): return cmath.polar(complex(value))
def from_polar(radius,angle): return cmath.rect(radius,angle)
def roots(value,n=2):
    if n<1: raise ValueError("n must be positive")
    z=complex(value); r=abs(z)**(1/n); theta=cmath.phase(z)
    return [cmath.rect(r,(theta+2*cmath.pi*k)/n) for k in range(n)]
