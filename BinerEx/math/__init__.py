"""Expanded mathematics API retaining the 1.x geometry helpers."""
from importlib import import_module
from .utils import average, clamp, distance, factorial, fibonacci, is_prime, lerp, median, percentage, remap
from .shapes import Shape, Circle, Ellipse, Polygon, Triangle, Square, Rectangle, RegularPentagon, RegularHexagon

__all__ = [
    "average", "clamp", "distance", "factorial", "fibonacci", "is_prime",
    "lerp", "median", "percentage", "remap",
    "Shape", "Circle", "Ellipse", "Polygon", "Triangle", "Square",
    "Rectangle", "RegularPentagon", "RegularHexagon",
]

_MATH_MODULES = ["arithmetic","algebra","calculus","combinatorics","complex","constants","differentiation","distributions","equations","finance","fractions","geometry","integration","interpolation","linear_algebra","matrix","number_theory","numerical","optimization","probability","random","regression","sequences","sets","statistics","trigonometry","units","vectors","transforms","analysis"]
def __getattr__(name):
    if name not in _MATH_MODULES:
        raise AttributeError(name)
    module = import_module(f".{name}", __name__)
    globals()[name] = module
    return module

__all__.extend(_MATH_MODULES)
