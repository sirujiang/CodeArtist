"""Render the eight subjects in the README."""

import argparse
import sys
from pathlib import Path

import cv2

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from render import render
from styles import STYLE_NAMES

ICONS = (
    "cell",
    "satellite",
    "robot",
    "fox",
    "dna",
    "rocket",
    "globe",
    "brain_bulb",
)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("out/selected"))
    parser.add_argument("--size", type=int, default=384)
    args = parser.parse_args()
    cv2.setNumThreads(1)
    for style in STYLE_NAMES:
        path = args.out / style
        path.mkdir(parents=True, exist_ok=True)
        for key in ICONS:
            render(key, args.size, style, seed=41).save(path / f"{key}.png")
