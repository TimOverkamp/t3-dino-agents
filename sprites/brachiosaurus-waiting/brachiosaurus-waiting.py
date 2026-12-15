#!/usr/bin/env python3
"""The brachiosaurus waiting pose without the speech bubble: the frames of ../brachiosaurus-asking with the
bubble corner (rows 0-6, columns 0-5) cleared. Used when the thread is done or waiting,
not asking you anything."""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "brachiosaurus-asking" / "brachiosaurus-asking.py"
BUBBLE_ROWS, BUBBLE_COLS = range(0, 7), range(0, 6)


def main() -> None:
    spec = importlib.util.spec_from_file_location("asking", SRC)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    m.FRAMES = [
        ["".join("." if y in BUBBLE_ROWS and x in BUBBLE_COLS else c for x, c in enumerate(row))
         for y, row in enumerate(frame)]
        for frame in m.FRAMES
    ]
    m.OUT_DIR = HERE
    m.main()


if __name__ == "__main__":
    main()
