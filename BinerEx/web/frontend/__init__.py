"""BinerEx feature namespace."""
from importlib import import_module
__all__ = ["accessibility","animations","assets","attributes","breakpoints","bundler","cache","charts","colors","components","cookies","css","csp","data","dialogs","dom","events","forms","html","icons","images","inputs","layouts","links","localization","markdown","manifest","metadata","navigation","notifications","pagination","performance","prefetch","responsive","routing","seo","snippets","spa","state","storage","styles","svg","tables","templates","themes","typography","urls","validation","versioning","widgets"]
def __getattr__(name):
    if name not in __all__: raise AttributeError(name)
    module=import_module(f".{name}",__name__)
    globals()[name]=module
    return module
