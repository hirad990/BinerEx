"""Geometric shape primitives with input validation."""
from __future__ import annotations

import math
from abc import ABC, abstractmethod


def _positive(value: float, label: str) -> float:
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        raise ValueError(f"{label} must be a positive finite number")
    number = float(value)
    if not math.isfinite(number) or number <= 0:
        raise ValueError(f"{label} must be a positive finite number")
    return number


class Shape(ABC):
    @abstractmethod
    def perimeter(self) -> float:
        ...

    @abstractmethod
    def area(self) -> float:
        ...

    def __repr__(self):
        return (f"{self.__class__.__name__}"
                f"(perimeter={self.perimeter():.2f}, area={self.area():.2f})")


class Circle(Shape):
    def __init__(self, r: float):
        self.r = _positive(r, "radius")

    def perimeter(self):
        return 2 * math.pi * self.r

    def area(self):
        return math.pi * self.r ** 2


class Ellipse(Shape):
    def __init__(self, a: float, b: float):
        self.a = _positive(a, "semi-major axis")
        self.b = _positive(b, "semi-minor axis")

    def perimeter(self):
        a, b = self.a, self.b
        h = ((a - b) ** 2) / ((a + b) ** 2)
        return math.pi * (a + b) * (1 + 3 * h / (10 + math.sqrt(4 - 3 * h)))

    def area(self):
        return math.pi * self.a * self.b


class Polygon(Shape):
    def __init__(self, n: int, side: float):
        if not isinstance(n, int) or isinstance(n, bool) or n < 3:
            raise ValueError("polygon must have at least 3 integer sides")
        self.n = n
        self.side = _positive(side, "side length")

    def perimeter(self):
        return self.n * self.side

    def area(self):
        return (self.n * self.side ** 2) / (4 * math.tan(math.pi / self.n))

    def apothem(self):
        return self.side / (2 * math.tan(math.pi / self.n))

    def interior_angle(self):
        return (self.n - 2) * 180 / self.n

    def interior_angle_sum(self):
        return (self.n - 2) * 180

    def __repr__(self):
        return (f"Polygon(n={self.n}, side={self.side}, "
                f"perimeter={self.perimeter():.2f}, area={self.area():.2f})")


class Triangle(Polygon):
    def __init__(self, a: float, b: float | None = None, c: float | None = None):
        if b is None and c is None:
            side = _positive(a, "side length")
            super().__init__(3, side)
            self.a = self.b = self.c = side
            return
        if b is None or c is None:
            raise ValueError("provide either one equilateral side or all three sides")
        self.a = _positive(a, "side a")
        self.b = _positive(b, "side b")
        self.c = _positive(c, "side c")
        if self.a + self.b <= self.c or self.a + self.c <= self.b or self.b + self.c <= self.a:
            raise ValueError("triangle side lengths must satisfy the triangle inequality")
        self.n = 3

    def perimeter(self):
        if hasattr(self, "side"):
            return super().perimeter()
        return self.a + self.b + self.c

    def area(self):
        if hasattr(self, "side"):
            return super().area()
        s = self.perimeter() / 2
        return math.sqrt(s * (s - self.a) * (s - self.b) * (s - self.c))


class Square(Polygon):
    def __init__(self, side: float):
        super().__init__(4, side)


class Rectangle(Shape):
    def __init__(self, w: float, h: float):
        self.w = _positive(w, "width")
        self.h = _positive(h, "height")

    def perimeter(self):
        return 2 * (self.w + self.h)

    def area(self):
        return self.w * self.h


class RegularPentagon(Polygon):
    def __init__(self, side: float):
        super().__init__(5, side)


class RegularHexagon(Polygon):
    def __init__(self, side: float):
        super().__init__(6, side)
