"""differentiation mathematics tools."""
def forward(function,x,step=1e-5): return (function(x+step)-function(x))/step
def central(function,x,step=1e-5): return (function(x+step)-function(x-step))/(2*step)
def partial(function,point,index,step=1e-5):
    left=list(point); right=list(point); left[index]+=step; right[index]-=step
    return (function(*left)-function(*right))/(2*step)
