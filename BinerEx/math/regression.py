"""regression mathematics tools."""
def linear_fit(xs,ys):
    if len(xs)!=len(ys) or len(xs)<2: raise ValueError("equal lists with at least two points required")
    mx=sum(xs)/len(xs); my=sum(ys)/len(ys); den=sum((x-mx)**2 for x in xs)
    if den==0: raise ValueError("x values must vary")
    slope=sum((x-mx)*(y-my) for x,y in zip(xs,ys))/den
    return {"slope":slope,"intercept":my-slope*mx}
def predict(model,x): return model["slope"]*x+model["intercept"]
