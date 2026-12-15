"""In-memory sliding-window rate limiter for single-process apps."""
from collections import defaultdict,deque
from time import monotonic
class RateLimiter:
    def __init__(self,limit,window):
        if limit<1 or window<=0: raise ValueError("limit and window must be positive")
        self.limit,self.window=int(limit),float(window); self._hits=defaultdict(deque)
    def allow(self,key,now=None):
        current=monotonic() if now is None else float(now); q=self._hits[key]
        while q and q[0]<=current-self.window: q.popleft()
        if len(q)>=self.limit: return False
        q.append(current); return True
    def remaining(self,key,now=None):
        current=monotonic() if now is None else float(now); q=self._hits[key]
        while q and q[0]<=current-self.window: q.popleft()
        return max(0,self.limit-len(q))
