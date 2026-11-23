import random
from functools import cache
from pathlib import Path
from typing import NamedTuple

import pygame

SCALING_FACTOR = 0.15
CELL_SIZE = 5
PIECES_NUMBER = 60
IMAGE_DIR = Path(__file__).parent / "basic"
CLEARENCE = 1


CLEARENCE_PX = CLEARENCE * CELL_SIZE


SCREEN_WIDTH = 1900
SCREEN_HEIGHT = 1000
EDGE_MARGIN = 50

MAX_STEPS_ITERATION = 1000
MAX_STEPS_TOTAL = 100000


class Cell(NamedTuple):
    """
    A CELL_SIZE x CELL_SIZE px cell in the grid, owned (occupied) by a piece.
    x and y are the coordinates of the upper left corner of the cell
    """

    x: int
    y: int


class Point(NamedTuple):
    """
    A point on the grid
    """

    x: int
    y: int


@cache
def load_piece_image(path: Path, size: tuple[int, int], rotation: int) -> pygame.Surface:
    """Load, scale (to the exact target size) and rotate an image once, then cache it."""
    image = pygame.image.load(path).convert_alpha()
    image = pygame.transform.smoothscale(image, size)
    return pygame.transform.rotate(image, rotation)


class Piece:
    """
    Element toru

    Obroty: 0 = down, 90 = right, 180 = up, 270 = left.
    """

    start_point: Point
    """start_point: Point - Koordynaty początkowe środka linii elementu toru"""

    end_point: Point
    """end_point: Point - Koordynaty końcowe środka linii elementu toru"""

    corner_pos: Point
    """corner_pos: Point - Koordynaty lewego górnego narożnika elementu toru (absolutne, po obrocie)"""

    start_rotation: int
    """start_rotation: int (0, 90, 180, 270) - Początkowy kąt obrotu elementu toru (kierunek wyjściowy poprzedniego elementu toru)"""

    end_rotation: int
    """end_rotation: int (0, 90, 180, 270) - Końcowy kąt obrotu elementu toru (kierunek wejściowy następnego elementu toru)"""

    relative_rotation: int
    """relative_rotation: int (0, 90, 180, 270) - Kąt obrotu elementu toru względem początkowego"""

    rotation: int
    """rotation: int (0, 90, 180, 270) - Bezwzględny kąt obrotu elementu toru"""

    relative_size: Point
    """relative_size: Point - Względny rozmiar elementu toru przed obrotem (szerokość, wysokość)"""

    size: Point
    """size: Point - Rozmiar elementu toru (absolutne, po obrocie, względem cornerPos) (szerokość w prawo, wysokość w dół)"""

    cells: set[Cell]
    """cells: set[Cell] - Zbiór komórek zajmowanych przez element toru"""

    cell_corner_1: Point
    """cell_corner_1: Point - Koordynaty lewego górnego narożnika obszaru zajmowanego przez element toru"""

    cell_corner_2: Point
    """cell_corner_2: Point - Koordynaty prawego dolnego narożnika obszaru zajmowanego przez element toru"""

    def __init__(self, start_point: Point, start_rotation: int):
        self.start_point = start_point
        self.start_rotation = start_rotation
        self.cells = set()

    def calculate_size(self):
        raise NotImplementedError

    def calculate_cell_corners(self):
        raise NotImplementedError

    def calculate_cells(self):
        x1 = self.cell_corner_1.x // CELL_SIZE * CELL_SIZE
        y1 = self.cell_corner_1.y // CELL_SIZE * CELL_SIZE
        x2 = -(-self.cell_corner_2.x // CELL_SIZE) * CELL_SIZE
        y2 = -(-self.cell_corner_2.y // CELL_SIZE) * CELL_SIZE
        for x in range(x1, x2, CELL_SIZE):
            for y in range(y1, y2, CELL_SIZE):
                self.cells.add(Cell(x, y))

    def distance_from_middle(self, point: Point) -> float:
        raise NotImplementedError

    def draw(self, surface: pygame.Surface):
        raise NotImplementedError


class Straight(Piece):
    """
    Prosta część toru
    """

    IMAGE_PATH = IMAGE_DIR / "straight.png"
    IMAGE_SIZE = (550, 720)

    def __init__(self, start_point: Point, start_rotation: int):
        super().__init__(start_point, start_rotation)

        self.relative_rotation = 0
        self.rotation = self.start_rotation
        self.end_rotation = self.start_rotation

        self.relative_size = Point(
            round(self.IMAGE_SIZE[0] * SCALING_FACTOR),
            round(self.IMAGE_SIZE[1] * SCALING_FACTOR),
        )

        self.set_corner_pos()
        self.set_end_point()

        self.calculate_size()
        self.calculate_cell_corners()
        self.calculate_cells()

    def set_corner_pos(self):
        if self.rotation == 0:  # down
            self.corner_pos = Point(self.start_point.x - self.relative_size.x // 2, self.start_point.y)
        elif self.rotation == 90:  # right
            self.corner_pos = Point(self.start_point.x, self.start_point.y - self.relative_size.x // 2)
        elif self.rotation == 180:  # up
            self.corner_pos = Point(self.start_point.x - self.relative_size.x // 2, self.start_point.y - self.relative_size.y)
        elif self.rotation == 270:  # left
            self.corner_pos = Point(self.start_point.x - self.relative_size.y, self.start_point.y - self.relative_size.x // 2)
        else:
            raise ValueError(f"Invalid rotation: {self.rotation}")

    def set_end_point(self):
        if self.rotation == 0:  # down
            self.end_point = Point(self.start_point.x, self.start_point.y + self.relative_size.y)
        elif self.rotation == 90:  # right
            self.end_point = Point(self.start_point.x + self.relative_size.y, self.start_point.y)
        elif self.rotation == 180:  # up
            self.end_point = Point(self.start_point.x, self.start_point.y - self.relative_size.y)
        elif self.rotation == 270:  # left
            self.end_point = Point(self.start_point.x - self.relative_size.y, self.start_point.y)
        else:
            raise ValueError(f"Invalid rotation: {self.rotation}")

    def calculate_size(self):
        if self.rotation in (0, 180):
            self.size = Point(self.relative_size.x, self.relative_size.y)
        elif self.rotation in (90, 270):
            self.size = Point(self.relative_size.y, self.relative_size.x)
        else:
            raise ValueError(f"Invalid rotation: {self.rotation}")

    def calculate_cell_corners(self):
        if self.rotation == 0:
            self.cell_corner_1 = Point(self.corner_pos.x - CLEARENCE_PX, self.corner_pos.y + CELL_SIZE)
            self.cell_corner_2 = Point(self.corner_pos.x + self.size.x + CLEARENCE_PX, self.corner_pos.y + self.size.y)

        if self.rotation == 90:
            self.cell_corner_1 = Point(self.corner_pos.x + CELL_SIZE, self.corner_pos.y - CLEARENCE_PX)
            self.cell_corner_2 = Point(self.corner_pos.x + self.size.x, self.corner_pos.y + self.size.y + CLEARENCE_PX)

        if self.rotation == 180:
            self.cell_corner_1 = Point(self.corner_pos.x - CLEARENCE_PX, self.corner_pos.y)
            self.cell_corner_2 = Point(
                self.corner_pos.x + self.size.x + CLEARENCE_PX, self.corner_pos.y + self.size.y - CELL_SIZE
            )

        if self.rotation == 270:
            self.cell_corner_1 = Point(self.corner_pos.x, self.corner_pos.y - CLEARENCE_PX)
            self.cell_corner_2 = Point(
                self.corner_pos.x + self.size.x - CELL_SIZE, self.corner_pos.y + self.size.y + CLEARENCE_PX
            )

    def draw(self, surface: pygame.Surface):
        image = load_piece_image(self.IMAGE_PATH, tuple(self.relative_size), self.rotation)
        surface.blit(image, self.corner_pos)


class StartFinish(Straight):
    """
    Element toru start/meta.
    """

    IMAGE_PATH = IMAGE_DIR / "start_finish.png"


class Intersection(Straight):
    """
    Element toru skrzyżowanie.
    """

    IMAGE_SIZE = (890, 890)
    IMAGE_PATH = IMAGE_DIR / "intersection.png"


class SpeedZoneEnd(Straight):
    """
    Element toru koniec strefy przyspieszenia.
    """

    IMAGE_PATH = IMAGE_DIR / "speed_end.png"


class Chicane(Straight):
    """
    Element toru szykana.
    """

    IMAGE_SIZE = (660, 1500)
    IMAGE_PATH = IMAGE_DIR / "chicane.png"


class FullRight(Piece):
    """
    A full 90° right turn (as seen by the vehicle).
    Image: entry in the middle of the top edge, exit in the middle of the left edge,
    road is a quarter ring around the top-left corner of the tile.
    """

    IMAGE_PATH = IMAGE_DIR / "right_full.png"
    IMAGE_SIZE = (720, 720)  # size of the source PNG in px
    ROAD_WIDTH = 550

    def __init__(self, start_point: Point, start_rotation: int):
        super().__init__(start_point, start_rotation)

        self.relative_rotation = -90
        self.rotation = self.start_rotation
        self.end_rotation = (self.start_rotation - 90) % 360

        self.relative_size = Point(
            round(self.IMAGE_SIZE[0] * SCALING_FACTOR),
            round(self.IMAGE_SIZE[1] * SCALING_FACTOR),
        )

        self.set_corner_pos()
        self.set_end_point()

        self.calculate_size()
        self.calculate_cell_corners()
        self.calculate_cells()

    def set_corner_pos(self):
        s = self.relative_size.x
        o = round((self.IMAGE_SIZE[0] - self.ROAD_WIDTH / 2) * SCALING_FACTOR)  # entry offset from the arc's corner
        i = s - o
        if self.rotation == 0:  # down
            self.corner_pos = Point(self.start_point.x - o, self.start_point.y)
        elif self.rotation == 90:  # right
            self.corner_pos = Point(self.start_point.x, self.start_point.y - i)
        elif self.rotation == 180:  # up
            self.corner_pos = Point(self.start_point.x - i, self.start_point.y - s)
        elif self.rotation == 270:  # left
            self.corner_pos = Point(self.start_point.x - s, self.start_point.y - o)
        else:
            raise ValueError(f"Invalid rotation: {self.rotation}")

    def set_end_point(self):
        o = round((self.IMAGE_SIZE[0] - self.ROAD_WIDTH / 2) * SCALING_FACTOR)
        if self.rotation == 0:  # down, exits to the screen's left
            self.end_point = Point(self.start_point.x - o, self.start_point.y + o)
        elif self.rotation == 90:  # right, exits downwards
            self.end_point = Point(self.start_point.x + o, self.start_point.y + o)
        elif self.rotation == 180:  # up, exits to the screen's right
            self.end_point = Point(self.start_point.x + o, self.start_point.y - o)
        elif self.rotation == 270:  # left, exits upwards
            self.end_point = Point(self.start_point.x - o, self.start_point.y - o)
        else:
            raise ValueError(f"Invalid rotation: {self.rotation}")

    def calculate_size(self):
        self.size = Point(self.relative_size.x, self.relative_size.y)

    def calculate_cell_corners(self):
        if self.rotation == 0:
            self.cell_corner_1 = Point(self.corner_pos.x, self.corner_pos.y + CELL_SIZE)
            self.cell_corner_2 = Point(
                self.corner_pos.x + self.size.x + CLEARENCE_PX, self.corner_pos.y + self.size.y + CLEARENCE_PX
            )

        if self.rotation == 90:
            self.cell_corner_1 = Point(self.corner_pos.x + CELL_SIZE, self.corner_pos.y - CLEARENCE_PX)
            self.cell_corner_2 = Point(self.corner_pos.x + self.size.x + CLEARENCE_PX, self.corner_pos.y + self.size.y)

        if self.rotation == 180:
            self.cell_corner_1 = Point(self.corner_pos.x - CLEARENCE_PX, self.corner_pos.y - CLEARENCE_PX)
            self.cell_corner_2 = Point(self.corner_pos.x + self.size.x, self.corner_pos.y + self.size.y - CELL_SIZE)

        if self.rotation == 270:
            self.cell_corner_1 = Point(self.corner_pos.x - CLEARENCE_PX, self.corner_pos.y)
            self.cell_corner_2 = Point(
                self.corner_pos.x + self.size.x - CELL_SIZE, self.corner_pos.y + self.size.y + CLEARENCE_PX
            )

    def draw(self, surface: pygame.Surface):
        image = load_piece_image(self.IMAGE_PATH, tuple(self.relative_size), self.rotation)
        surface.blit(image, self.corner_pos)


class FullLeft(Piece):
    """
    A full 90° left turn (as seen by the vehicle).
    Image: entry in the middle of the top edge, exit in the middle of the right edge,
    road is a quarter ring around the top-right corner of the tile.
    """

    IMAGE_PATH = IMAGE_DIR / "left_full.png"
    IMAGE_SIZE = (720, 720)  # size of the source PNG in px
    ROAD_WIDTH = 550

    def __init__(self, start_point: Point, start_rotation: int):
        super().__init__(start_point, start_rotation)

        self.relative_rotation = 90
        self.rotation = self.start_rotation
        self.end_rotation = (self.start_rotation + 90) % 360

        self.relative_size = Point(
            round(self.IMAGE_SIZE[0] * SCALING_FACTOR),
            round(self.IMAGE_SIZE[1] * SCALING_FACTOR),
        )

        self.set_corner_pos()
        self.set_end_point()

        self.calculate_size()
        self.calculate_cell_corners()
        self.calculate_cells()

    def set_corner_pos(self):
        s = self.relative_size.x
        o = round((self.IMAGE_SIZE[0] - self.ROAD_WIDTH / 2) * SCALING_FACTOR)  # entry offset from the arc's corner
        i = s - o
        if self.rotation == 0:  # down
            self.corner_pos = Point(self.start_point.x - i, self.start_point.y)
        elif self.rotation == 90:  # right
            self.corner_pos = Point(self.start_point.x, self.start_point.y - o)
        elif self.rotation == 180:  # up
            self.corner_pos = Point(self.start_point.x - o, self.start_point.y - s)
        elif self.rotation == 270:  # left
            self.corner_pos = Point(self.start_point.x - s, self.start_point.y - i)
        else:
            raise ValueError(f"Invalid rotation: {self.rotation}")

    def set_end_point(self):
        o = round((self.IMAGE_SIZE[0] - self.ROAD_WIDTH / 2) * SCALING_FACTOR)
        if self.rotation == 0:  # down, exits to the screen's right
            self.end_point = Point(self.start_point.x + o, self.start_point.y + o)
        elif self.rotation == 90:  # right, exits upwards
            self.end_point = Point(self.start_point.x + o, self.start_point.y - o)
        elif self.rotation == 180:  # up, exits to the screen's left
            self.end_point = Point(self.start_point.x - o, self.start_point.y - o)
        elif self.rotation == 270:  # left, exits downwards
            self.end_point = Point(self.start_point.x - o, self.start_point.y + o)
        else:
            raise ValueError(f"Invalid rotation: {self.rotation}")

    def calculate_size(self):
        self.size = Point(self.relative_size.x, self.relative_size.y)

    def calculate_cell_corners(self):
        if self.rotation == 0:
            self.cell_corner_1 = Point(self.corner_pos.x - CLEARENCE_PX, self.corner_pos.y + CELL_SIZE)
            self.cell_corner_2 = Point(self.corner_pos.x + self.size.x, self.corner_pos.y + self.size.y + CLEARENCE_PX)

        if self.rotation == 90:
            self.cell_corner_1 = Point(self.corner_pos.x + CELL_SIZE, self.corner_pos.y)
            self.cell_corner_2 = Point(
                self.corner_pos.x + self.size.x + CLEARENCE_PX, self.corner_pos.y + self.size.y + CLEARENCE_PX
            )

        if self.rotation == 180:
            self.cell_corner_1 = Point(self.corner_pos.x, self.corner_pos.y - CLEARENCE_PX)
            self.cell_corner_2 = Point(
                self.corner_pos.x + self.size.x + CLEARENCE_PX, self.corner_pos.y + self.size.y - CELL_SIZE
            )

        if self.rotation == 270:
            self.cell_corner_1 = Point(self.corner_pos.x - CLEARENCE_PX, self.corner_pos.y - CLEARENCE_PX)
            self.cell_corner_2 = Point(self.corner_pos.x + self.size.x - CELL_SIZE, self.corner_pos.y + self.size.y)

    def draw(self, surface: pygame.Surface):
        image = load_piece_image(self.IMAGE_PATH, tuple(self.relative_size), self.rotation)
        surface.blit(image, self.corner_pos)


PIECE_WEIGHTS = {Straight: 12, FullLeft: 10, FullRight: 10, Intersection: 1, Chicane: 1}

import ctypes
import sys

if sys.platform == "win32":
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)  # Windows 8.1+
    except Exception:  # noqa: BLE001
        ctypes.windll.user32.SetProcessDPIAware()


def main():

    # pieces: list[Piece] = [StartFinish(Point(900, 20), 0)]

    # next_piece = input("Enter the next piece type (s, l, r, e) or '0' to exit: ")
    # while next_piece != "0":
    #     if next_piece == "e":
    #         pieces.append(StartFinish(pieces[-1].end_point, pieces[-1].end_rotation))
    #         break
    #     elif next_piece == "s":
    #         pieces.append(Straight(pieces[-1].end_point, pieces[-1].end_rotation))
    #     elif next_piece == "l":
    #         pieces.append(FullLeft(pieces[-1].end_point, pieces[-1].end_rotation))
    #     elif next_piece == "r":
    #         pieces.append(FullRight(pieces[-1].end_point, pieces[-1].end_rotation))
    #     else:
    #         print("Invalid piece type. Please enter 'sf', 's', 'l', 'r', or '0' to exit.")
    #         continue

    #     print(
    #         f"Added piece: {next_piece} at position {pieces[-1].start_point} with rotation {pieces[-1].start_rotation}"
    #     )
    #     next_piece = input("Enter the next piece type (sf, s, l, r) or '0' to exit: ")

    step_limit = 100000
    pieces, steps = generate_track(StartFinish(Point(300, 50), 0), PIECES_NUMBER)
    step_current = steps
    while pieces is None and step_current < step_limit:
        print(f"Failed to generate a track in {steps} steps, trying again...")
        pieces, steps = generate_track(StartFinish(Point(300, 50), 0), PIECES_NUMBER)
        step_current += steps

    if pieces is None:
        raise RuntimeError(f"Could not generate a track, even after {step_limit} steps.")

    print(f"Generated track in {step_current} steps")

    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Track Generator")
    clock = pygame.time.Clock()

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        screen.fill((255, 255, 255))
        for piece in pieces:
            piece.draw(screen)
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


def is_inside_screen(piece: Piece) -> bool:
    left, top = piece.corner_pos
    right = left + piece.size.x
    bottom = top + piece.size.y
    return (
        left >= EDGE_MARGIN
        and top >= EDGE_MARGIN
        and right <= SCREEN_WIDTH - EDGE_MARGIN
        and bottom <= SCREEN_HEIGHT - EDGE_MARGIN
    )


def try_finish(last: Piece, occupied: set[Cell]) -> list[Piece] | None:
    """StartFinish + Straight after `last`, with room left for one more Straight (not added)."""
    occupied = set(occupied)
    chain: list[Piece] = []
    prev = last
    for piece_type in (SpeedZoneEnd, Straight, StartFinish, Straight):
        candidate = piece_type(prev.end_point, prev.end_rotation)
        if not (is_inside_screen(candidate) and candidate.cells.isdisjoint(occupied)):
            return None
        occupied |= candidate.cells
        chain.append(candidate)
        prev = candidate
    return chain[:3]


def weighted_order() -> list[type[Piece]]:
    """All piece types in random order, higher weight = more likely to be tried first.
    Stored so that .pop() takes the next one to try (the end of the list is tried first)."""
    types = list(PIECE_WEIGHTS)
    weights = [PIECE_WEIGHTS[t] for t in types]
    order = []
    while types:
        i = random.choices(range(len(types)), weights=weights)[0]
        order.append(types.pop(i))
        weights.pop(i)
    return order[::-1]


def generate_track(first_piece: Piece, length: int) -> tuple[list[Piece] | None, int]:
    """Build a random track of `length` pieces with backtracking.
    Returns None if no valid track exists."""
    if not is_inside_screen(first_piece):
        return None, 0

    pieces: list[Piece] = [first_piece]
    occupied_cells: set[Cell] = set(first_piece.cells)
    untried_types = [weighted_order()]

    steps = 0
    while steps < MAX_STEPS_ITERATION:
        steps += 1

        if len(pieces) == length - 2:
            suffix = try_finish(pieces[-1], occupied_cells)
            if suffix is not None:
                return pieces + suffix, steps
            untried_types[-1].clear()

        if not untried_types[-1]:
            # dead end: every type failed after this piece, so remove it (backtrack)
            if len(pieces) == 1:
                return None, steps  # even the first piece can't be extended
            untried_types.pop()
            removed = pieces.pop()
            occupied_cells -= removed.cells
            continue

        piece_type = untried_types[-1].pop()
        last = pieces[-1]
        candidate = piece_type(last.end_point, last.end_rotation)

        if is_inside_screen(candidate) and candidate.cells.isdisjoint(occupied_cells):
            pieces.append(candidate)
            occupied_cells |= candidate.cells
            untried_types.append(weighted_order())

    if len(pieces) < length:
        return None, steps
    return pieces, steps


if __name__ == "__main__":
    main()
