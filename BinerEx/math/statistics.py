"""statistics mathematics tools."""
import statistics as _statistics
def describe(values):
    data=list(values)
    if not data: raise ValueError("values cannot be empty")
    return {"count":len(data),"mean":_statistics.fmean(data),"median":_statistics.median(data),"min":min(data),"max":max(data),"stdev":_statistics.stdev(data) if len(data)>1 else 0.0}
def percentile(values,percent):
    data=sorted(values)
    if not data: raise ValueError("values cannot be empty")
    if not 0<=percent<=100: raise ValueError("percent must be 0..100")
    index=(len(data)-1)*percent/100; lo=int(index); hi=min(lo+1,len(data)-1)
    return data[lo]+(data[hi]-data[lo])*(index-lo)
