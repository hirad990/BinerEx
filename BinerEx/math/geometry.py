"""geometry mathematics tools."""
import math
def circle_area(radius): return math.pi*radius**2
def circle_perimeter(radius): return 2*math.pi*radius
def rectangle_area(width,height): return width*height
def triangle_area(a,b,c):
    s=(a+b+c)/2
    if min(a,b,c)<=0 or max(a,b,c)>=s: raise ValueError("invalid triangle sides")
    return math.sqrt(s*(s-a)*(s-b)*(s-c))
