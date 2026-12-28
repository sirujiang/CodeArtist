"""First colour proof. Replace or extend these paint passes for the chosen medium."""

import cv2 as cv
import numpy as np
from PIL import Image

from planning import stroke_width


def value(rgb):
    return sum(a * b for a, b in zip(rgb, (0.299, 0.587, 0.114)))


def plan(doc, style):
    palette = {k: list(bytes.fromhex(v)) for k, v in style["palette"].items()}
    painted = {}
    background = list(bytes.fromhex(style["background"].lstrip("#")))
    for op in doc["operations"]:
        role = op["color_role"]
        target = style["roles"].get(role, "body")
        if role == "base" and "alternate" in palette:
            # Use a warm/cool native cue to choose among the style's own pigments.
            warm = op["source_color"][0] - op["source_color"][2]
            body = palette["body"]
            other = palette["alternate"]
            if (
                (body[0] - body[2]) * (other[0] - other[2]) < 0
                and warm * (other[0] - other[2]) > 0
                and abs(warm) > 16
            ):
                target = "alternate"
        under = painted.get(op["under"], background)
        y = value(under)
        mark = op["purpose"] == "symbol"
        stroke = op["kind"] == "line"
        if stroke:
            op["pen"] = stroke_width(op, doc["size"], op["width"])
        rgb = palette[target]
        if not mark and not stroke and role in ("base", "secondary", "skin"):
            # Limit native colour to a light tint shared across the whole set.
            w = style["source_tint"]
            rgb = [round((1 - w) * a + w * b) for a, b in zip(rgb, op["source_color"])]
        delta = abs(y - value(rgb))
        if role == "base" and op["under"] and not stroke and not mark and delta < 25:
            edge = palette["dark" if y > 136 else "light"]
            rgb = [round(0.73 * c + 0.27 * e) for c, e in zip(rgb, edge)]
        elif delta < (style["min_symbol_delta"] if mark else 42 if stroke else 25):
            candidates = (
                ("dark", "light")
                if stroke or mark
                else ("body", "secondary", "cream", "shade", "accent")
            )
            if op["under"] or mark or stroke or not style.get("outline"):
                target = min(
                    candidates,
                    key=lambda k: abs(
                        abs(y - value(palette[k])) - (173 if mark or stroke else 76)
                    ),
                )
                rgb = palette[target]
        if not op["omit"]:
            painted[op["id"]] = rgb
        op.update(ink=target, rgb=rgb)


def apply(doc, style, size, seed):
    n = max(512, size * 2)
    canvas = np.zeros((n, n, 4), np.uint8)
    for op in doc["operations"]:
        p = np.rint(np.array(op["points"]) * n / 512).astype(np.int32)
        rgba = (*op["rgb"], 255)
        if op["kind"] == "line":
            cv.polylines(canvas, [p], False, rgba, max(1, round(op["pen"] * n / 512)))
        else:
            rings = [p] + [
                np.rint(np.array(q) * n / 512).astype(np.int32)
                for q in op.get("holes", [])
            ]
            cv.fillPoly(canvas, rings, rgba)
            if (
                style.get("outline")
                and op["purpose"] in ("body", "structure")
                and value(op["rgb"]) > 150
            ):
                pen = (*bytes.fromhex(style["palette"]["dark"]), 255)
                cv.polylines(
                    canvas, rings, True, pen, max(1, round(style["outline"] * n / 512))
                )
    return Image.fromarray(canvas).resize((size, size), Image.Resampling.LANCZOS)
