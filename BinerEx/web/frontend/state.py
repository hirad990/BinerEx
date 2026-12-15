"""Observable state store."""
from copy import deepcopy
class Store:
    def __init__(self,initial=None): self._state=deepcopy(dict(initial or {})); self._listeners=[]
    def get(self,key,default=None): return self._state.get(key,default)
    def snapshot(self): return deepcopy(self._state)
    def set(self,key,value):
        old=self._state.get(key); self._state[key]=value
        if old!=value:
            for callback in tuple(self._listeners): callback(key,value,old)
        return value
    def update(self,values):
        for key,value in values.items(): self.set(key,value)
        return self
    def subscribe(self,callback):
        if not callable(callback): raise TypeError("callback must be callable")
        self._listeners.append(callback)
        return lambda: self._listeners.remove(callback) if callback in self._listeners else None
