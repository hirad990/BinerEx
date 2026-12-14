import math
from abc import ABC, abstractmethod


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
        if r <= 0:
            raise ValueError("Radius must be positive")
        self.r = r

    def perimeter(self):
        return 2 * math.pi * self.r

    def area(self):
        return math.pi * self.r ** 2


class Ellipse(Shape):
    def __init__(self, a: float, b: float):
        if a <= 0 or b <= 0:
            raise ValueError("Semi-axes must be positive")
        self.a, self.b = a, b

    def perimeter(self):
        a, b = self.a, self.b
        h = ((a - b) ** 2) / ((a + b) ** 2)
        return math.pi * (a + b) * (1 + 3 * h / (10 + math.sqrt(4 - 3 * h)))

    def area(self):
        return math.pi * self.a * self.b


class Polygon(Shape):
    def __init__(self, n: int, side: float):
        if n < 3:
            raise ValueError("Polygon must have at least 3 sides")
        if side <= 0:
            raise ValueError("Side length must be positive")
        self.n = n
        self.side = side

    def perimeter(self):
        return self.n * self.side

    def area(self):
        return (self.n * self.side ** 2) / (4 * math.tan(math.pi / self.n))

    def apothem(self):
        return self.side / (2 * math.tan(math.pi / self.n))

    def interior_angle(self):
        return (self.n - 2) * 180 / self.n

    def __repr__(self):
        return (f"Polygon(n={self.n}, side={self.side}, "
                f"perimeter={self.perimeter():.2f}, "
                f"area={self.area():.2f})")


class Triangle(Polygon):
    def __init__(self, a: float, b: float = None, c: float = None):
        if b is None and c is None:
            super().__init__(3, a)
            self.a = self.b = self.c = a
        else:
            self.a, self.b, self.c = a, b, c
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
        self.side = side

    def perimeter(self):
        return 4 * self.side

    def area(self):
        return self.side ** 2


class Rectangle(Shape):
    def __init__(self, w: float, h: float):
        self.w, self.h = w, h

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