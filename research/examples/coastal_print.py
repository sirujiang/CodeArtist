"""Coastal Print · 海岸版画. A standalone example of a two-pass screen print."""

import cv2 as cv
import numpy as np
from PIL import Image
from planning import stream, stroke_width


def value(color):
    return 0.299 * color[0] + 0.587 * color[1] + 0.114 * color[2]


def plan(doc, style):
    colors = {k: list(bytes.fromhex(v)) for k, v in style["palette"].items()}
    painted = {}
    doc["palette"] = "coastal_print"
    for op in doc["operations"]:
        role = op["color_role"]
        color = style["roles"].get(role, "surf")
        under = painted.get(op["under"], "ivory")
        difference = abs(value(colors[color]) - value(colors[under]))
        line = op["kind"] == "line"
        if line or op["purpose"] == "symbol":
            if difference < 78:
                color = "ivory" if value(colors[under]) < 145 else "navy"
            op["pen"] = stroke_width(op, doc["size"], op["width"])
        elif under == color and not op.get("outside") and op["under"]:
            color = {"surf": "foam", "navy": "sea", "ivory": "foam"}.get(color, color)
        painted[op["id"]] = color
        op["rgb"] = colors[color]
        op["plate"] = color
        op["outline"] = (
            not line
            and op["span_px"] > 4
            and op["purpose"] not in {"symbol", "ornament"}
            and not (under == "navy" and not op.get("outside"))
        )


def apply(doc, style, size, seed):
    # Work in print space. The halftone screen stays aligned across adjacent shapes.
    n = max(640, size * 2)
    s = n / 512
    brush = style["brush"]
    ink = np.array(list(bytes.fromhex(style["palette"]["navy"])))
    canvas = np.zeros((n, n, 4), dtype=np.uint8)
    grid = np.zeros((n, n), dtype=np.uint8)
    pitch = max(3 * n / size, brush["spacing"] * s)
    radius = max(1, round(brush["dot_radius"] * s))
    for j, y in enumerate(np.arange(0, n, pitch)):
        for x in np.arange((j % 2) * pitch / 2, n, pitch):
            cv.circle(grid, (round(x), round(y)), radius, 1, -1)
    for op in doc["operations"]:
        pts = np.rint(np.asarray(op["points"]) * s).astype(np.int32)
        color = (*op["rgb"], 255)
        if op["kind"] == "line":
            width = max(1, round(op["pen"] * s))
            cv.polylines(canvas, [pts], False, color, width)
            continue
        rings = [pts] + [
            np.rint(np.array(h) * s).astype(np.int32) for h in op.get("holes", [])
        ]
        cv.fillPoly(canvas, rings, color)
        # Shade only inside the lower and right edges. Small marks are solid.
        if op["span_px"] >= 15 and op["plate"] != "navy":
            x, y, w, h = cv.boundingRect(pts)
            x, y, w, h = (
                max(x, 0),
                max(y, 0),
                min(w, n - max(x, 0)),
                min(h, n - max(y, 0)),
            )
            if w <= 0 or h <= 0:
                continue
            bands = np.zeros((h, w), dtype=np.uint8)
            cv.fillPoly(bands, rings, 1, offset=(-x, -y))
            offset = round(min(w, h) * brush["shade_width"])
            cv.fillPoly(bands, rings, 0, offset=(-x - offset, -y - offset))
            mask = bands.astype(bool)
            crop = canvas[y : y + h, x : x + w, :3]
            rgb = np.array(op["rgb"])
            crop[mask] = 0.83 * rgb + 0.17 * ink
            crop[mask & (grid[y : y + h, x : x + w] > 0)] = 0.31 * rgb + 0.69 * ink
        if op["outline"]:
            width = round(min(brush["outline"] * s, op["span_px"] * n / size * 0.17))
            cv.polylines(canvas, rings, True, (*ink.tolist(), 255), max(1, width))
    texture = (
        stream(seed, "paper").normal(0, brush["grain"], (n, n, 1)).astype(np.int16)
    )
    canvas[..., :3] = np.clip(canvas[..., :3] + texture, 0, 255)
    return Image.fromarray(canvas).resize((size, size), Image.Resampling.LANCZOS)
