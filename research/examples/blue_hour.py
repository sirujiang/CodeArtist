"""Blue Hour · 暮蓝灯影. Render any catalog icon without the reference image."""
import argparse
import json
import sys
from pathlib import Path

import cv2 as cv
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from planning import stream
from render import render
from examples import coastal_print


def plan(doc, style):
    # Share the print example's contrast rules for symbols and adjoining fills.
    coastal_print.plan(doc, style)
    doc["palette"] = "blue_hour"


def apply(doc, style, size, seed):
    n = max(512, size * 2)
    scale = n / 512
    paint = np.zeros((n, n, 4), np.uint8)
    gold = np.zeros((n, n), np.uint8)
    brush = style["brush"]
    navy = tuple(bytes.fromhex(style["palette"]["navy"]))
    for op in doc["operations"]:
        paths = [np.rint(np.asarray(p) * scale).astype(np.int32)
                 for p in [op["points"], *op.get("holes", [])]]
        rgba = (*op["rgb"], 255)
        light = 255 if op["plate"] in ("coral", "sun") else 0
        if op["kind"] == "line":
            width = max(1, round(op["pen"] * scale))
            cv.polylines(paint, paths, False, rgba, width)
            cv.polylines(gold, paths, False, light, width)
        else:
            cv.fillPoly(paint, paths, rgba)
            cv.fillPoly(gold, paths, light)
            if op["outline"]:
                cv.polylines(paint, paths, True, (*navy, 255), round(3 * scale))

    # Drag broken strokes uphill, with finer flecks crossing the broad scumbles.
    y, x = np.indices((n, n), dtype=np.float32)
    def strokes(length, tilt):
        noise = stream(seed, f"stroke/{length}").standard_normal((n, n), dtype=np.float32)
        radius = round(length * scale)
        kernel = np.zeros((2 * radius + 1,) * 2, np.float32)
        rise = round(radius * tilt)
        cv.line(kernel, (0, radius + rise), (2 * radius, radius - rise), 1)
        field = cv.filter2D(noise, -1, kernel / kernel.sum())
        field = cv.GaussianBlur(field, (0, 0), max(.45, radius / 11))
        return field / field.std()

    grain = strokes(5, .45)
    drag = strokes(19, .32)
    paint = cv.remap(paint, x + grain * scale, y + drag * scale, cv.INTER_LINEAR)
    rgb = paint[:, :, :3].astype(np.float32)
    # Cool skylight along the upper edge, amber spill around the brightest marks.
    sky = np.clip(1.1 - y / n, 0, 1) * .45
    rgb *= (1 - .35 * (y / n) ** 2)[..., None]
    rgb += sky[..., None] * ([91, 179, 225] - rgb)
    halo = cv.GaussianBlur(gold.astype(np.float32) / 255, (0, 0), brush["glow"] * scale)
    rgb += halo[..., None] * [125, 59, 5]
    dry = grain * .55 + drag * .45 + strokes(2, .1) * .28
    rgb += dry[..., None] * brush["grain"]
    paint[:, :, :3] = np.clip(rgb, 0, 255)
    return Image.fromarray(paint).resize((size, size), Image.Resampling.LANCZOS)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("icons", nargs="*", default=["planet", "telescope", "satellite"])
    parser.add_argument("--out", type=Path, default=Path("out/blue_hour"))
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    config = json.loads(Path(__file__).with_suffix(".json").read_text())
    for icon in args.icons:
        render(icon, 384, (sys.modules[__name__], config)).save(args.out / f"{icon}.png")
