"""Window and controls for the training project on logging."""

import logging
import os
import tkinter as tk

from falling_blocks import HEIGHT, WIDTH, Board

logger = logging.getLogger("blocks")
CELL_SIZE = 30
FRAME_MS = 500
BACKGROUND = "#141a23"


def configure_logging() -> None:
    raw = os.getenv("LOG_LEVEL", "DEBUG").strip().upper()
    levels = logging.getLevelNamesMapping()
    handlers: list[logging.Handler] = [
        logging.StreamHandler(),
        logging.FileHandler("tetris.log", encoding="utf-8"),
    ]
    logging.basicConfig(
        level=levels.get(raw, logging.DEBUG),
        format="%(levelname)s %(name)s — %(message)s",
        handlers=handlers,
    )
    if raw not in levels:
        logger.warning("LOG_LEVEL=%r не распознан, используется DEBUG.", raw)


class GameWindow:
    def __init__(self, root: tk.Tk, board: Board) -> None:
        self.root = root
        self.board = board
        root.title("Падающие блоки")
        self.grid = tk.Canvas(
            root,
            width=WIDTH * CELL_SIZE,
            height=HEIGHT * CELL_SIZE,
            bg=BACKGROUND,
            highlightthickness=0,
        )
        self.grid.pack()
        self.caption = tk.StringVar(value="Счёт: 0")
        tk.Label(root, textvariable=self.caption).pack(fill="x")

        for key, motion in {"Left": (-1, 0), "Right": (1, 0), "Down": (0, 1)}.items():
            self.bind_move(key, *motion)
        root.bind("<Up>", self.turn)
        root.bind("<KeyPress-e>", self.show_error)
        root.bind("<KeyPress-E>", self.show_error)
        self.paint()
        root.after(FRAME_MS, self.next_frame)

    def bind_move(self, key: str, dx: int, dy: int) -> None:
        def move(_event: tk.Event) -> None:
            self.board.move(dx, dy)
            self.paint()

        self.root.bind(f"<{key}>", move)

    def turn(self, _event: tk.Event) -> None:
        self.board.rotate()
        self.paint()

    def show_error(self, _event: tk.Event) -> None:
        logger.error("Демонстрационное событие по клавише E.")

    def paint(self) -> None:
        self.grid.delete("all")
        cells = self.board.settled.copy()
        if not self.board.finished:
            cells.update(
                (cell, self.board.active.color) for cell in self.board.active.cells
            )
        for (x, y), fill in cells.items():
            left, top = x * CELL_SIZE, y * CELL_SIZE
            self.grid.create_rectangle(
                left,
                top,
                left + CELL_SIZE,
                top + CELL_SIZE,
                fill=fill,
                outline=BACKGROUND,
            )
        status = "Игра окончена. " if self.board.finished else ""
        self.caption.set(f"{status}Счёт: {self.board.score}")

    def next_frame(self) -> None:
        self.board.tick()
        self.paint()
        if not self.board.finished:
            self.root.after(FRAME_MS, self.next_frame)


def main() -> int:
    configure_logging()
    try:
        root = tk.Tk()
        GameWindow(root, Board())
        logger.info("Игровое окно открыто.")
        root.mainloop()
    except tk.TclError:
        logger.critical("Графическая сессия недоступна.", exc_info=True)
        return 1
    logger.info("Игровое окно закрыто.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
