import logging
import os
import subprocess
import sys
from dataclasses import replace
from pathlib import Path

import pytest

from falling_blocks import HEIGHT, PIECES, WIDTH, Board


@pytest.fixture
def board() -> Board:
    return Board(lambda: PIECES[0])


def test_motion_and_rotation_respect_occupied_cells(board):
    board.move(1, 1)
    assert (board.active.x, board.active.y) == (4, 1)
    board.settled[(4, 2)] = "#eee"
    before = board.active
    board.rotate()
    assert board.active == before


def test_clearing_bottom_row_shifts_tiles_down(board):
    board.active = replace(board.active, x=0, y=HEIGHT - 1)
    board.settled = {(x, HEIGHT - 1): "#eee" for x in range(4, WIDTH)}
    board.settled[(9, HEIGHT - 2)] = "#aaa"
    board.tick()
    assert board.settled == {(9, HEIGHT - 1): "#aaa"}
    assert board.score == 100
    assert board.active.y == 0


def test_blocked_spawn_emits_critical(board, caplog):
    board.settled[board.active.cells[0]] = "#eee"
    with caplog.at_level(logging.CRITICAL, logger="blocks"):
        board.spawn()
    assert board.finished
    assert caplog.records[-1].levelno == logging.CRITICAL


@pytest.mark.parametrize(
    ("level", "expected"),
    [
        ("DEBUG", ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]),
        (" error ", ["ERROR", "CRITICAL"]),
    ],
)
def test_logging_reaches_both_destinations(tmp_path, level, expected):
    project = Path(__file__).resolve().parents[1]
    result = subprocess.run(
        [
            sys.executable,
            "-c",
            "import logging, main; main.configure_logging(); "
            "[(main.logger.log(value, 'event')) for value in (10, 20, 30, 40, 50)]",
        ],
        env={
            **os.environ,
            "PYTHONPATH": str(project),
            "LOG_LEVEL": level,
            "PYTHONIOENCODING": "utf-8",
        },
        cwd=tmp_path,
        capture_output=True,
        encoding="utf-8",
        check=True,
        timeout=5,
    )
    actual = (tmp_path / "tetris.log").read_text(encoding="utf-8")
    assert result.stderr == actual
    assert [line.split()[0] for line in actual.splitlines()] == expected
