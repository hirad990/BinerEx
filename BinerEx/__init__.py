"""BinerEx — a compact, batteries-included Python utility toolkit.

The original helper API remains available. Feature modules are loaded lazily,
so importing BinerEx does not require Tkinter or optional desktop components.
"""
from __future__ import annotations

from copy import deepcopy
from importlib import import_module
from inspect import signature

__version__ = "2.0.0"
__version_info__ = (2, 0, 0)


def parse(*args):
    """Print values separated by a single space (legacy convenience helper)."""
    print(*args, end="")


def foreach(iterable, callback):
    """Run callback for each item; callbacks may accept (item) or (item, index)."""
    try:
        callback_signature = signature(callback)
        accepts_index = True
        try:
            callback_signature.bind(None, None)
        except TypeError:
            accepts_index = False
    except (TypeError, ValueError):
        accepts_index = False

    for index, item in enumerate(iterable):
        if accepts_index:
            callback(item, index)
        else:
            callback(item)


def do_while(body, condition):
    """Execute body at least once, then repeat while condition() is true."""
    while True:
        body()
        if not condition():
            break


def do_while_val(body, condition):
    """do_while variant returning the last value produced by body()."""
    last = None
    while True:
        last = body()
        if not condition():
            break
    return last


def map_(iterable, fn):
    """JavaScript-style Array.map."""
    return [fn(item) for item in iterable]


def filter_(iterable, fn):
    """JavaScript-style Array.filter."""
    return [item for item in iterable if fn(item)]


_MISSING = object()


def reduce_(iterable, fn, initial=_MISSING):
    """Reduce an iterable; explicit None is supported as an initial value."""
    iterator = iter(iterable)
    if initial is _MISSING:
        try:
            accumulator = next(iterator)
        except StopIteration as exc:
            raise TypeError("reduce() of empty iterable with no initial value") from exc
    else:
        accumulator = initial
    for item in iterator:
        accumulator = fn(accumulator, item)
    return accumulator


def find_(iterable, fn, default=None):
    """Return the first item matching fn, or default."""
    for item in iterable:
        if fn(item):
            return item
    return default


def some_(iterable, fn):
    return any(fn(item) for item in iterable)


def every_(iterable, fn):
    return all(fn(item) for item in iterable)


def includes(iterable, value):
    return value in iterable


def keys(obj):
    return list(obj.keys())


def values(obj):
    return list(obj.values())


def entries(obj):
    return list(obj.items())


def assign(target, *sources):
    """Shallow-merge mappings into target and return target."""
    for source in sources:
        target.update(source)
    return target


def typeof(value):
    """Return a JavaScript-like type label for common Python values."""
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, (int, float, complex)):
        return "number"
    if isinstance(value, str):
        return "string"
    if isinstance(value, (list, tuple, set, frozenset)):
        return "array"
    if isinstance(value, dict):
        return "object"
    if callable(value):
        return "function"
    return type(value).__name__


def is_nullish(value):
    return value is None


def coalesce(*items):
    """Return the first value that is not None."""
    for item in items:
        if item is not None:
            return item
    return None


def ternary(condition, if_true, if_false):
    return if_true if condition else if_false


def range_(start, stop=None, step=1):
    """Return a list produced by range(); accepts one or two bounds."""
    if stop is None:
        start, stop = 0, start
    return list(range(start, stop, step))


class ClassMaker:
    """Build a lightweight class from fields, methods, properties and bases.

    Example:
        Person = ClassMaker(
            name="Person",
            fields={"name": "", "age": 0},
            methods={"greet": lambda self: f"Hello {self.name}"},
        )
        person = Person(name="Hirad", age=14)
    """

    def __init__(self, name="MyClass", fields=None, methods=None,
                 class_methods=None, static_methods=None,
                 properties=None, init=None, bases=()):
        self._name = name
        self._fields = dict(fields or {})
        self._methods = dict(methods or {})
        self._class_methods = dict(class_methods or {})
        self._static_methods = dict(static_methods or {})
        self._properties = dict(properties or {})
        self._init = init
        self._bases = bases
        self._cls = self._build()

    def _build(self):
        fields = self._fields
        custom_init = self._init

        def __init__(instance, **kwargs):
            for key, default in fields.items():
                setattr(instance, key, deepcopy(kwargs.get(key, default)))
            for key, value in kwargs.items():
                if key not in fields:
                    setattr(instance, key, value)
            if custom_init:
                custom_init(instance, **kwargs)

        def __repr__(instance):
            items = ", ".join(f"{key}={getattr(instance, key, None)!r}" for key in fields)
            return f"{instance.__class__.__name__}({items})"

        def to_dict(instance):
            return {key: getattr(instance, key) for key in fields}

        @classmethod
        def from_dict(cls, data):
            return cls(**{key: data.get(key, fields.get(key)) for key in fields})

        namespace = {
            "__init__": __init__,
            "__repr__": __repr__,
            "to_dict": to_dict,
            "from_dict": from_dict,
            "__doc__": f"Class generated by BinerEx ClassMaker: {self._name}",
        }
        namespace.update(self._methods)
        namespace.update({key: classmethod(value) for key, value in self._class_methods.items()})
        namespace.update({key: staticmethod(value) for key, value in self._static_methods.items()})

        for key, spec in self._properties.items():
            if callable(spec):
                namespace[key] = property(spec)
            else:
                getter, setter = spec
                namespace[key] = property(getter, setter)

        return type(self._name, self._bases or (object,), namespace)

    def __call__(self, *args, **kwargs):
        return self._cls(*args, **kwargs)

    @property
    def cls(self):
        """Return the generated Python class."""
        return self._cls

    def __repr__(self):
        return f"<ClassMaker {self._name}>"


_MODULES = {
    "color", "db", "font", "graphic", "system",
    "text", "collections", "validators", "crypto", "timing",
    "decorators", "filesystem", "console", "config", "math", "cli",
    "web", "data", "security", "network", "devtools", "module_registry",
}


def __getattr__(name: str):
    """Load feature modules on first access."""
    if name not in _MODULES:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    module = import_module(f".{name}", __name__)
    globals()[name] = module
    return module


def __dir__():
    return sorted(set(globals()) | _MODULES)


__all__ = [
    "__version__", "__version_info__", "parse", "foreach", "do_while",
    "do_while_val", "map_", "filter_", "reduce_", "find_", "some_",
    "every_", "includes", "keys", "values", "entries", "assign",
    "typeof", "is_nullish", "coalesce", "ternary", "range_", "ClassMaker",
    *_MODULES,
]
