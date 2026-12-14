# __init__.py
"""
__init__.py — ابزارهای عمومی + میان‌برهای سبک جاوااسکریپت + ClassMaker
"""

__version__ = "Dev 0.2.0"


# ============================================================
#  توابع پایه
# ============================================================

def parse(*args):
    for i in args:
        print(i, end=" ")


# ============================================================
#  foreach — پیمایش هر چیز قابل‌پیمایش
# ============================================================

def foreach(iterable, callback):
    """
    مثل Array.forEach در جاوااسکریپت.

    callback می‌تواند ۱ یا ۲ آرگومان بگیرد:
        foreach(items, lambda x: ...)
        foreach(items, lambda x, i: ...)
    """
    for i, item in enumerate(iterable):
        try:
            callback(item, i)
        except TypeError:
            callback(item)


# ============================================================
#  do-while — حداقل یک بار اجرا
# ============================================================

def do_while(body, condition):
    """
    بدنه حداقل یک بار اجرا می‌شود، سپس تا وقتی condition True است ادامه می‌دهد.

        count = 0
        do_while(lambda: ..., lambda: count < 5)
    """
    while True:
        body()
        if not condition():
            break


def do_while_val(body, condition):
    """
    نسخه‌ای که مقدار برگشتی body را نگه می‌دارد و در پایان برمی‌گرداند.

        result = do_while_val(lambda: get_next(), lambda: not done())
    """
    last = None
    while True:
        last = body()
        if not condition():
            break
    return last


# ============================================================
#  ابزارهای ضروری از JS
# ============================================================

def map_(iterable, fn):
    """Array.map"""
    return [fn(x) for x in iterable]


def filter_(iterable, fn):
    """Array.filter"""
    return [x for x in iterable if fn(x)]


def reduce_(iterable, fn, initial=None):
    """Array.reduce"""
    it = iter(iterable)
    if initial is None:
        try:
            acc = next(it)
        except StopIteration:
            raise TypeError("reduce() of empty iterable with no initial value")
    else:
        acc = initial
    for x in it:
        acc = fn(acc, x)
    return acc


def find_(iterable, fn, default=None):
    """Array.find"""
    for x in iterable:
        if fn(x):
            return x
    return default


def some_(iterable, fn):
    """Array.some"""
    return any(fn(x) for x in iterable)


def every_(iterable, fn):
    """Array.every"""
    return all(fn(x) for x in iterable)


def includes(iterable, value):
    """Array.includes"""
    return value in iterable


def keys(obj):
    """Object.keys"""
    return list(obj.keys())


def values(obj):
    """Object.values"""
    return list(obj.values())


def entries(obj):
    """Object.entries"""
    return list(obj.items())


def assign(target, *sources):
    """Object.assign — ادغام سطحی دیکشنری‌ها"""
    for src in sources:
        target.update(src)
    return target


def typeof(value):
    """typeof سبک JS"""
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, (int, float)):
        return "number"
    if isinstance(value, str):
        return "string"
    if isinstance(value, (list, tuple)):
        return "array"
    if isinstance(value, dict):
        return "object"
    if callable(value):
        return "function"
    return type(value).__name__


def is_nullish(value):
    """null یا undefined معادل None در پایتون"""
    return value is None


def coalesce(*values):
    """?? عملگر — اولین مقدار غیر None"""
    for v in values:
        if v is not None:
            return v
    return None


def ternary(condition, if_true, if_false):
    """condition ? a : b"""
    return if_true if condition else if_false


def range_(start, stop=None, step=1):
    """range سبک JS — list برمی‌گرداند"""
    if stop is None:
        start, stop = 0, start
    return list(range(start, stop, step))


# ============================================================
#  ClassMaker — ساخت کلاس ساده‌تر
# ============================================================

class ClassMaker:
    """
    ساخت کلاس به‌صورت داینامیک و ساده.

    مثال:
        Person = ClassMaker(
            name="Person",
            fields={"name": "", "age": 0},
            methods={
                "greet": lambda self: f"سلام {self.name}",
            },
        )
        p = Person(name="علی", age=30)
        p.greet()          # "سلام علی"
        p.name = "رضا"
        p.to_dict()        # {"name": "رضا", "age": 30}

    ویژگی‌ها:
      • fields: فیلدهای نمونه با مقدار پیش‌فرض
      • methods: متدهای کلاس (اولین آرگومان self)
      • class_methods: متدهای کلاس (اولین آرگومان cls)
      • static_methods: متدهای استاتیک
      • properties: پراپرتی‌ها (getter/setter)
      • init: سازنده سفارشی (اختیاری)
      • __repr__ خودکار
      • to_dict / from_dict خودکار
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

        def __init__(self, **kwargs):
            for k, v in fields.items():
                setattr(self, k, kwargs.get(k, v))
            for k, v in kwargs.items():
                if k not in fields:
                    setattr(self, k, v)
            if custom_init:
                custom_init(self, **kwargs)

        def __repr__(self):
            items = ", ".join(f"{k}={getattr(self, k, None)!r}" for k in fields)
            return f"{self.__class__.__name__}({items})"

        def to_dict(self):
            return {k: getattr(self, k) for k in fields}

        @classmethod
        def from_dict(cls, data):
            return cls(**{k: data.get(k, fields.get(k)) for k in fields})

        namespace = {
            "__init__": __init__,
            "__repr__": __repr__,
            "to_dict": to_dict,
            "from_dict": from_dict,
            "__doc__": f"کلاس ساخته‌شده با ClassMaker: {self._name}",
        }

        # متدها
        for mname, mfunc in self._methods.items():
            namespace[mname] = mfunc

        # متدهای کلاس
        for mname, mfunc in self._class_methods.items():
            namespace[mname] = classmethod(mfunc)

        # متدهای استاتیک
        for mname, mfunc in self._static_methods.items():
            namespace[mname] = staticmethod(mfunc)

        # پراپرتی‌ها: هر مقدار می‌تواند تابع یا (getter, setter) باشد
        for pname, pspec in self._properties.items():
            if callable(pspec):
                namespace[pname] = property(pspec)
            else:
                getter, setter = pspec
                namespace[pname] = property(getter, setter)

        cls = type(self._name, self._bases or (object,), namespace)
        return cls

    def __call__(self, *args, **kwargs):
        return self._cls(*args, **kwargs)

    @property
    def cls(self):
        return self._cls

    def __repr__(self):
        return f"<ClassMaker {self._name}>"


# ============================================================
#  مثال استفاده (در صورت اجرای مستقیم)
# ============================================================

if __name__ == "__main__":
    # foreach
    foreach(["a", "b", "c"], lambda x, i: print(f"{i}: {x}"))

    # do-while
    count = [0]
    def body():
        count[0] += 1
        print("اجرا", count[0])
    do_while(body, lambda: count[0] < 3)

    # ClassMaker
    Person = ClassMaker(
        name="Person",
        fields={"name": "", "age": 0},
        methods={
            "greet": lambda self: f"سلام {self.name}",
        },
        class_methods={
            "from_string": lambda cls, s: cls(name=s, age=0),
        },
        static_methods={
            "kind": lambda: "انسان",
        },
        properties={
            "upper_name": lambda self: self.name.upper(),
        },
    )

    p = Person(name="علی", age=30)
    print(p, "->", p.greet(), "->", p.upper_name)
    print(Person.kind())
    p2 = Person.from_string("سارا")
    print(p2.to_dict())