"""BinerEx feature namespace."""
from importlib import import_module
__all__ = ["frontend","backend"]
def __getattr__(name):
    if name not in __all__: raise AttributeError(name)
    module=import_module(f".{name}",__name__)
    globals()[name]=module
    return module
