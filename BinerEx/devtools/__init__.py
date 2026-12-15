"""BinerEx feature namespace."""
from importlib import import_module
__all__ = ["benchmarks","profiling","testing","fixtures","plugins","introspection","typing","metadata","packaging","versioning","logging","tracing","diagnostics","environment","subprocess","paths","project","cli","docs","scaffold"]
def __getattr__(name):
    if name not in __all__: raise AttributeError(name)
    module=import_module(f".{name}",__name__)
    globals()[name]=module
    return module
