"""transforms mathematics tools."""
import math
def translate(point,offset): return tuple(a+b for a,b in zip(point,offset))
def scale(point,factor): return tuple(a*factor for a in point)
def rotate2d(point,angle):
    x,y=point; c=math.cos(angle); s=math.sin(angle)
    return (x*c-y*s,x*s+y*c)
