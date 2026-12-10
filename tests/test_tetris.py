import os
import subprocess
import sys
import tkinter as tk
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

from main import COLS, ROWS, SHAPES, TetrisApp


class TetrisTest(unittest.TestCase):
    def setUp(self) -> None:
        self.enterContext(patch("main.tk.Canvas"))
        self.enterContext(patch("main.random.randint", return_value=0))
        self.game = TetrisApp(Mock(spec=tk.Tk))

    def press(self, keysym: str) -> None:
        event = tk.Event()
        event.keysym = keysym
        self.game.handle_key(event)

    def test_arrow_keys_move_piece(self) -> None:
        x, y = self.game.x, self.game.y
        self.press("Right")
        self.press("Down")
        self.assertEqual((self.game.x, self.game.y), (x + 1, y + 1))

    def test_piece_stops_at_wall(self) -> None:
        self.game.x = 0
        with self.assertLogs("TetrisLogger", level="WARNING") as logs:
            self.press("Left")
        self.assertEqual(self.game.x, 0)
        self.assertEqual(logs.records[0].levelname, "WARNING")

    def test_rotation_stops_against_existing_block(self) -> None:
        self.game.grid[self.game.y + 1][self.game.x] = "#ffffff"
        with self.assertLogs("TetrisLogger", level="WARNING"):
            self.press("Up")
        self.assertEqual(self.game.shape, SHAPES[0])

    def test_full_line_is_cleared_and_scores_100(self) -> None:
        self.game.x = 0
        self.game.y = ROWS - 1
        self.game.grid[-1][4:] = ["#ffffff"] * (COLS - 4)

        with self.assertLogs("TetrisLogger", level="INFO"):
            self.game.update_game()
        self.assertEqual(self.game.score, 100)
        self.assertEqual(self.game.grid[-1], [None] * COLS)
        self.assertEqual(len(self.game.grid), ROWS)

    def test_spawn_collision_ends_game(self) -> None:
        self.game.grid[0][self.game.x] = "#ffffff"
        with self.assertLogs("TetrisLogger", level="CRITICAL"):
            self.game.new_piece()
        self.assertTrue(self.game.game_over)

    def test_error_demo_keeps_game_running(self) -> None:
        with self.assertLogs("TetrisLogger", level="ERROR") as logs:
            self.press("e")
        self.assertEqual(logs.records[0].levelname, "ERROR")
        self.assertFalse(self.game.game_over)


class LoggingTest(unittest.TestCase):
    def test_log_level_applies_to_console_and_file(self) -> None:
        source = """
import logging
from main import configure_logging, logger

configure_logging()
for level in (logging.DEBUG, logging.INFO, logging.WARNING, logging.ERROR,
              logging.CRITICAL):
    logger.log(level, logging.getLevelName(level))
"""
        project = Path(__file__).resolve().parents[1]
        all_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        for value, expected_levels, warning in (
            ("DEBUG", all_levels, None),
            (" error ", ["ERROR", "CRITICAL"], None),
            (
                "DEBIG",
                ["WARNING", *all_levels],
                "Неизвестный LOG_LEVEL 'DEBIG'. Используется DEBUG.",
            ),
        ):
            with self.subTest(level=value), TemporaryDirectory() as temp_dir:
                result = subprocess.run(
                    [sys.executable, "-c", source],
                    cwd=temp_dir,
                    env={
                        **os.environ,
                        "PYTHONPATH": str(project),
                        "PYTHONIOENCODING": "utf-8",
                        "LOG_LEVEL": value,
                    },
                    check=True,
                    capture_output=True,
                )
                log = (Path(temp_dir) / "tetris.log").read_bytes()
                self.assertEqual(log.splitlines(), result.stderr.splitlines())
                lines = log.decode("utf-8").splitlines()
                self.assertEqual(
                    [line.split("|")[1].strip() for line in lines], expected_levels
                )
                if warning:
                    self.assertTrue(lines[0].endswith(warning))
