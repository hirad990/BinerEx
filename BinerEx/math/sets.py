"""sets mathematics tools."""
def union(*items):
    result=set()
    for item in items: result.update(item)
    return result
def intersection(*items):
    if not items: return set()
    result=set(items[0])
    for item in items[1:]: result.intersection_update(item)
    return result
def difference(left,right): return set(left)-set(right)
