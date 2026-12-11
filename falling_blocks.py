"""Grid rules for the falling-block game, independent of Tk."""

import logging
from collections.abc import Callable
from dataclasses import dataclass, replace
from random import choice

log = logging.getLogger("blocks")
Cell = tuple[int, int]

WIDTH = 10
HEIGHT = 20

PIECES: tuple[tuple[str, tuple[Cell, ...]], ...] = (
    ("#4ac7d9", ((0, 0), (1, 0), (2, 0), (3, 0))),
    ("#f0aa61", ((2, 0), (0, 1), (1, 1), (2, 1))),
    ("#4b7df4", ((0, 0), (0, 1), (1, 1), (2, 1))),
    ("#f0d56c", ((0, 0), (1, 0), (0, 1), (1, 1))),
    ("#67c391", ((1, 0), (2, 0), (0, 1), (1, 1))),
    ("#ae83f5", ((1, 0), (0, 1), (1, 1), (2, 1))),
    ("#ed7280", ((0, 0), (1, 0), (1, 1), (2, 1))),
)


@dataclass(frozen=True)
class Piece:
    color: str
    offsets: tuple[Cell, ...]
    x: int
    y: int = 0

    @property
    def cells(self) -> tuple[Cell, ...]:
        return tuple((self.x + dx, self.y + dy) for dx, dy in self.offsets)

    def turned(self) -> "Piece":
        height = max(y for _, y in self.offsets)
        return replace(self, offsets=tuple((height - y, x) for x, y in self.offsets))


def draw_piece() -> tuple[str, tuple[Cell, ...]]:
    return choice(PIECES)


class Board:
    def __init__(
        self, choose: Callable[[], tuple[str, tuple[Cell, ...]]] = draw_piece
    ) -> None:
        self.choose = choose
        self.settled: dict[Cell, str] = {}
        self.score = 0
        self.finished = False
        self.active = self.spawn()

    def fits(self, piece: Piece) -> bool:
        return all(
            0 <= x < WIDTH and y < HEIGHT and (x, y) not in self.settled
            for x, y in piece.cells
        )

    def spawn(self) -> Piece:
        color, shape = self.choose()
        piece = Piece(color, shape, WIDTH // 2 - (max(x for x, _ in shape) + 1) // 2)
        log.debug("Новая фигура на позиции %s", piece.cells)
        if not self.fits(piece):
            self.finished = True
            log.critical("Для новой фигуры нет свободного места.")
        return piece

    def apply(self, candidate: Piece, action: str) -> bool:
        if self.finished:
            return False
        if not self.fits(candidate):
            log.warning("Ход «%s» заблокирован.", action)
            return False
        self.active = candidate
        log.debug("Ход «%s»: %s", action, candidate.cells)
        return True

    def move(self, dx: int, dy: int) -> None:
        self.apply(
            replace(self.active, x=self.active.x + dx, y=self.active.y + dy), "сдвиг"
        )

    def rotate(self) -> None:
        self.apply(self.active.turned(), "поворот")

    def tick(self) -> None:
        if self.finished:
            return
        below = replace(self.active, y=self.active.y + 1)
        if self.fits(below):
            self.active = below
            return
        self.settled.update((cell, self.active.color) for cell in self.active.cells)
        self.clear_rows()
        self.active = self.spawn()

    def clear_rows(self) -> None:
        full = {
            y
            for y in range(HEIGHT)
            if all((x, y) in self.settled for x in range(WIDTH))
        }
        if not full:
            return
        self.settled = {
            (x, y + sum(row > y for row in full)): color
            for (x, y), color in self.settled.items()
            if y not in full
        }
        self.score += len(full) * 100
        log.info("Удалено строк: %d. Счёт: %d.", len(full), self.score)
