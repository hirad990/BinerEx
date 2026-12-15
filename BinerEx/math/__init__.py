"""Mathematics utilities and geometric shapes."""
from .utils import average, clamp, distance, factorial, fibonacci, is_prime, lerp, median, percentage, remap
from .shapes import Shape, Circle, Ellipse, Polygon, Triangle, Square, Rectangle, RegularPentagon, RegularHexagon

__all__ = [
    "average", "clamp", "distance", "factorial", "fibonacci", "is_prime",
    "lerp", "median", "percentage", "remap",
    "Shape", "Circle", "Ellipse", "Polygon", "Triangle", "Square",
    "Rectangle", "RegularPentagon", "RegularHexagon",
]
