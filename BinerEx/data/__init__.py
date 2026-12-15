"""BinerEx feature namespace."""
from importlib import import_module
__all__ = ["json","csv","xml","toml","serialization","schema","table","dataframe","query","pipeline","transform","merge","diff","tree","graph","cache","compression","encoding","decoding","validation"]
def __getattr__(name):
    if name not in __all__: raise AttributeError(name)
    module=import_module(f".{name}",__name__)
    globals()[name]=module
    return module
