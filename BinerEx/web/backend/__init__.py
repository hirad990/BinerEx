"""BinerEx feature namespace."""
from importlib import import_module
__all__ = ["api","app","auth","cache","configuration","cors","csrf","database","dependencies","email","endpoints","errors","events","files","filters","health","headers","http","i18n","jobs","jsonrpc","logging","middleware","migrations","models","monitoring","pagination","permissions","rate_limit","requests","responses","routing","schemas","serializers","sessions","settings","signals","sockets","staticfiles","storage","tasks","templates","transactions","uploads","urls","users","validation","webhooks","websocket","workers"]
def __getattr__(name):
    if name not in __all__: raise AttributeError(name)
    module=import_module(f".{name}",__name__)
    globals()[name]=module
    return module
