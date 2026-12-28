"""Build a portable, offline CodeArtist Research catalog from rendered white-stock PNGs."""

import argparse
import base64
import io
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
from PIL import Image

from prototypes import CATALOG, SECTIONS
from render import STYLES, render
from styles import ordered_styles, style_names


def _make(job):
    root, style, key, size = job
    cv2.setNumThreads(1)
    path = root / style / f"{key}.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    render(key, size=size, style=style).save(path)


def _thumb(path):
    with Image.open(path) as im:
        if im.mode != "RGB" or "transparency" in im.info:
            raise ValueError(f"Expected opaque RGB PNG at {path}")
        data = io.BytesIO()
        im.save(data, "WEBP", quality=92, method=3)
        return base64.b64encode(data.getvalue()).decode("ascii")


def export(source, target, styles=STYLES):
    ordered = ordered_styles(styles)
    content = {
        "sections": SECTIONS,
        "items": list(CATALOG.values()),
        "styles": ordered,
        "labels": {key: style_names(key) for key in ordered},
    }
    template = (Path(__file__).parent / "templates" / "gallery.html").read_text(
        encoding="utf8"
    )
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", encoding="utf8") as out:
        head, tail = template.split("/*ICON_DATA*/")
        out.write(head)
        out.write(json.dumps(content, ensure_ascii=False).replace("</", "<\\/"))
        out.write(";const tiles={")
        for style in ordered:
            out.write(json.dumps(style) + ":{")
            for key in CATALOG:
                out.write(
                    json.dumps(key)
                    + ':"'
                    + _thumb(source / style / f"{key}.png")
                    + '",'
                )
            out.write("},")
        out.write("};")
        out.write(tail)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("out/library"))
    parser.add_argument("--size", type=int, default=256)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--styles", nargs="+", choices=STYLES, default=STYLES)
    a = parser.parse_args()
    if a.size < 64 or a.workers < 1:
        parser.error("Use size >=64 and at least one worker")
    root = a.out / "png"
    with ProcessPoolExecutor(max_workers=a.workers) as pool:
        for style in a.styles:
            list(
                pool.map(
                    _make, [(root, style, key, a.size) for key in CATALOG], chunksize=3
                )
            )
            print(style, len(CATALOG), flush=True)
    export(root, a.out / "index.html", a.styles)
