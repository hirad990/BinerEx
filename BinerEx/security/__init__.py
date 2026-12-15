"""BinerEx feature namespace."""
from importlib import import_module
__all__ = ["audit","certificates","encryption","hashing","headers","hmac","passwords","permissions","policies","redaction","sanitization","secrets","signing","tokens","validation"]
def __getattr__(name):
    if name not in __all__: raise AttributeError(name)
    module=import_module(f".{name}",__name__)
    globals()[name]=module
    return module
