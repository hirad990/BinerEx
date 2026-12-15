"""BinerEx feature namespace."""
from importlib import import_module
__all__ = ["client","cookies","dns","headers","http","ip","multipart","retry","backoff","sockets","url","websocket","content_types","proxy","response"]
def __getattr__(name):
    if name not in __all__: raise AttributeError(name)
    module=import_module(f".{name}",__name__)
    globals()[name]=module
    return module
