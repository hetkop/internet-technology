import logging
import random
import tkinter as tk

# Настройка логирования (вывод в консоль PyCharm и в файл tetris.log)
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    datefmt="%H:%M:%S",
    handlers=[
        logging.FileHandler("tetris.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("TetrisLogger")

COLS, ROWS = 10, 20
BLOCK_SIZE = 30
WIDTH, HEIGHT = COLS * BLOCK_SIZE, ROWS * BLOCK_SIZE

COLORS = ["#00F0F0", "#0000F0", "#F0A000", "#F0F000", "#00F000", "#A000F0", "#F00000"]

SHAPES = [
    [[1, 1, 1, 1]],
    [[1, 0, 0], [1, 1, 1]],
    [[0, 0, 1], [1, 1, 1]],
    [[1, 1], [1, 1]],
    [[0, 1, 1], [1, 1, 0]],
    [[0, 1, 0], [1, 1, 1]],
    [[1, 1, 0], [0, 1, 1]]
]


class TetrisApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Tetris + Logging")
        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg="#101018")
        self.canvas.pack()

        self.grid = [[None for _ in range(COLS)] for _ in range(ROWS)]
        self.score = 0
        self.game_over = False

        self.root.bind("<Key>", self.handle_key)
        logger.info("Окно игры запущено.")
        self.new_piece()
        self.update_game()

    def new_piece(self):
        idx = random.randint(0, len(SHAPES) - 1)
        self.shape = SHAPES[idx]
        self.color = COLORS[idx]
        self.x = COLS // 2 - len(self.shape[0]) // 2
        self.y = 0
        logger.debug(f"Новая фигура (тип {idx}) создана на координатах x={self.x}, y={self.y}")

        if self.check_collision(self.x, self.y, self.shape):
            self.game_over = True
            logger.critical("CRITICAL: Стакан переполнен! Игра завершена (Game Over).")

    def check_collision(self, adj_x, adj_y, shape):
        for r, row in enumerate(shape):
            for c, val in enumerate(row):
                if val:
                    nx, ny = adj_x + c, adj_y + r
                    if nx < 0 or nx >= COLS or ny >= ROWS:
                        return True
                    if ny >= 0 and self.grid[ny][nx] is not None:
                        return True
        return False

    def rotate_piece(self):
        rotated = [list(row) for row in zip(*self.shape[::-1])]
        if not self.check_collision(self.x, self.y, rotated):
            self.shape = rotated
            logger.debug("Фигура повернута.")
        else:
            logger.warning("Поворот невозможен: мешает стена или другие блоки.")

    def lock_piece(self):
        for r, row in enumerate(self.shape):
            for c, val in enumerate(row):
                if val:
                    self.grid[self.y + r][self.x + c] = self.color
        logger.debug("Фигура зафиксирована на поле.")
        self.clear_lines()
        self.new_piece()

    def clear_lines(self):
        new_grid = [row for row in self.grid if any(val is None for val in row)]
        lines = ROWS - len(new_grid)
        if lines > 0:
            for _ in range(lines):
                new_grid.insert(0, [None for _ in range(COLS)])
            self.grid = new_grid
            self.score += lines * 100
            logger.info(f"Собрано линий: {lines}. Текущий счет: {self.score}")

    def handle_key(self, event):
        if self.game_over:
            return

        if event.keysym == "Left":
            if not self.check_collision(self.x - 1, self.y, self.shape):
                self.x -= 1
            else:
                logger.warning("Попытка сдвига влево за границу поля.")
        elif event.keysym == "Right":
            if not self.check_collision(self.x + 1, self.y, self.shape):
                self.x += 1
            else:
                logger.warning("Попытка сдвига вправо за границу поля.")
        elif event.keysym == "Down":
            if not self.check_collision(self.x, self.y + 1, self.shape):
                self.y += 1
        elif event.keysym == "Up":
            self.rotate_piece()
        elif event.keysym.lower() == "e":
            try:
                _ = 1 / 0
            except ZeroDivisionError:
                logger.error("Тестовая ошибка (ERROR): нажата клавиша E (деление на ноль перехвачено).")
        else:
            logger.warning(f"Нажата неизвестная клавиша: {event.keysym}")

        self.draw()

    def update_game(self):
        if not self.game_over:
            if not self.check_collision(self.x, self.y + 1, self.shape):
                self.y += 1
            else:
                self.lock_piece()
            self.draw()
            self.root.after(500, self.update_game)

    def draw(self):
        self.canvas.delete("all")
        for r in range(ROWS):
            for c in range(COLS):
                x1, y1 = c * BLOCK_SIZE, r * BLOCK_SIZE
                x2, y2 = x1 + BLOCK_SIZE, y1 + BLOCK_SIZE
                color = self.grid[r][c] if self.grid[r][c] else "#181824"
                self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="#282838")

        if not self.game_over:
            for r, row in enumerate(self.shape):
                for c, val in enumerate(row):
                    if val:
                        x1 = (self.x + c) * BLOCK_SIZE
                        y1 = (self.y + r) * BLOCK_SIZE
                        self.canvas.create_rectangle(
                            x1, y1, x1 + BLOCK_SIZE, y1 + BLOCK_SIZE,
                            fill=self.color, outline="#FFFFFF"
                        )


if __name__ == "__main__":
    try:
        root = tk.Tk()
        app = TetrisApp(root)
        root.mainloop()
        logger.info("Окно игры закрыто пользователем.")
    except Exception as e:
        logger.critical(f"Критическая ошибка запуска: {e}")
