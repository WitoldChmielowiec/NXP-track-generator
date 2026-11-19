import pygame


class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __add__(self, other):
        return Point(self.x + other.x, self.y + other.y)

    def __sub__(self, other):
        return Point(self.x - other.x, self.y - other.y)

    def __repr__(self):
        return f"Point({self.x}, {self.y})"

    def __eq__(self, other):
        return self.x == other.x and self.y == other.y


class Piece:
    def __init__(
        self, startPoint, endPoint, pos, startRotation, relativeRotation, relativeSize
    ):
        """
        startPoint: Point - Koordynaty początkowe środka linii elementu toru
        endPoint: Point - Koordynaty końcowe środka linii elementu toru
        pos: Point - Koordynaty pozycji elementu toru (lewy górny róg)
        startRotation: int - Początkowy kąt obrotu elementu toru (0, 90, 180, 270)
        relativeRotation: int - Kąt obrotu elementu toru względem początkowego (0, 90, 180, 270)
        rotation: int - Bezwzględny kąt obrotu elementu toru (0, 90, 180, 270)
        relativeSize: Point - Względny rozmiar elementu toru (szerokość, wysokość)
        """

        if relativeRotation not in [0, 90, 180, 270]:
            raise ValueError(
                f"Relative rotation must be 0, 90, 180, or 270 degrees. Current value: {relativeRotation}"
            )

        self.startPoint = startPoint
        self.endPoint = endPoint
        self.pos = pos
        self.startRotation = startRotation
        self.relativeRotation = relativeRotation
        self.rotation = (startRotation + relativeRotation) % 360
        self.relativeSize = relativeSize
