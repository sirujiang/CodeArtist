"""Paper Gouache · 暖纸水粉. Layered opaque paint, broken glazes and pressure ink."""

import cv2 as cv
import numpy as np
from PIL import Image
from planning import stream, stroke_width

NATIVE_GLAZES = True


def plan(doc, style):
    for op in doc["operations"]:
        tint = style["tints"].get(op.get("pigment", op["color_role"]))
        op["rgb"] = list(bytes.fromhex(tint)) if tint else op["source_color"]
        if op.get("fine"):
            op["omit"] = op["span_px"] < 0.48
        if op["kind"] == "line":
            op["pen"] = stroke_width(op, doc["size"], op["width"])
        else:
            op.setdefault("edge", min(2.9, op["span_px"] * 0.055 * 512 / doc["size"]))
        op.setdefault("nib", list(bytes.fromhex(style["ink"])))


def field(rng, h, w, dx, dy):
    noise = rng.standard_normal(
        (max(2, round(h / dy)), max(2, round(w / dx))), dtype=np.float32
    )
    return cv.resize(noise, (w, h), interpolation=cv.INTER_CUBIC)


def bristle_path(pts, rng, amplitude, closed):
    if amplitude <= 0.01:
        return pts
    arr = np.vstack([pts, pts[:1]]) if closed else pts
    steps = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(arr, axis=0), axis=1))]
    if steps[-1] < 1:
        return pts
    count = max(3, round(steps[-1] / max(1.1, amplitude * 0.68)))
    t = np.linspace(0.0, steps[-1], count, endpoint=not closed)
    xy = np.column_stack([np.interp(t, steps, v) for v in arr.T])
    return xy + rng.normal(0, amplitude * 0.54, size=xy.shape)


def apply(doc, style, size, seed):
    brush = style["brush"]
    side = max(1536, min(3600, size * 2)) if size > 512 else max(480, size * 2)
    scale = side / 512
    aw, ah = doc.get("aspect", (1, 1))
    height = round(side * ah / aw)
    origin = np.array([0.0, (side - height) * 0.5])
    paper = list(bytes.fromhex(doc["background"]))
    image = np.empty((height, side, 3), np.float32)
    image[:] = paper
    rng = stream(seed, "gouache-paper")
    tooth = rng.standard_normal((height, side), dtype=np.float32)
    bloom = field(rng, height, side, 8 * scale, 9 * scale)
    grain = field(rng, height, side, 1.1 * scale, 2.7 * scale)
    masks = {}
    needed = {op.get("clip") for op in doc["operations"]}
    for op in doc["operations"]:
        rng = stream(seed, op["id"])
        pts = np.asarray(op["points"]) * scale - origin
        closed = op["kind"] == "surface"
        rough = op.get("tooth", 0) * scale
        width = op.get("edge" if closed else "pen", 0) * scale
        pad = 4 + int(width + 4 * rough)
        x, y = np.maximum(np.floor(pts.min(axis=0)).astype(int) - pad, 0)
        x2, y2 = np.minimum(np.ceil(pts.max(axis=0)).astype(int) + pad, [side, height])
        h, w = y2 - y, x2 - x
        if w <= 0 or h <= 0:
            continue
        rr = np.s_[y:y2, x:x2]
        target = image[rr]
        dry = grain[rr]
        paper_grain = tooth[rr]
        pigment = np.asarray(op["rgb"], np.float32)
        points = bristle_path(pts - [x, y], rng, rough, closed)
        q = np.rint(points * 16).astype(np.int32)
        alpha = op.get("opacity", 1)
        clip = op.get("clip")
        if clip:
            if clip not in masks:
                continue
            alpha = alpha * masks[clip][rr]
        if closed:
            mask = np.zeros((h, w), np.uint8)
            rings = [q] + [
                np.rint((np.array(a) * scale - origin - [x, y]) * 16).astype(np.int32)
                for a in op.get("holes", [])
            ]
            cv.fillPoly(mask, rings, 255, lineType=cv.LINE_AA, shift=4)
            coverage = mask.astype(np.float32) / 255
            if op["id"] in needed:
                masks[op["id"]] = np.zeros((height, side), np.float32)
                masks[op["id"]][rr] = coverage
            if rough > 0.5:
                coverage *= np.clip(
                    1.03 + (dry * 0.62 + paper_grain * 0.38) * min(0.34, 0.11 * rough),
                    0.1,
                    1,
                )
            t = coverage * alpha
            value = (
                np.linspace(0.5, -0.5, h, dtype=np.float32)[:, None] * 0.85
                + np.linspace(0.55, -0.5, w, dtype=np.float32)[None, :] * 0.5
            )
            tone = (
                value * brush["light"] + (bloom[rr] * 0.68 + dry * 0.5) * brush["bloom"]
            )
            target += (pigment + tone[..., None] - target) * t[..., None]
        if width > 0:
            mask = np.zeros((h, w), np.uint8)
            # Integer center lines with 4-bit subpixel positioning and a variable ink load.
            thickness = max(1, round(width) - 1)
            cv.polylines(mask, [q], closed, 255, thickness, cv.LINE_AA, 4)
            coverage = mask.astype(np.float32) / 255
            if thickness == 1 and width > 1.5:
                fringe = cv.dilate(coverage, np.ones((3, 3), np.uint8))
                coverage += (fringe - coverage) * min(0.9, (width - 1.5) * 0.46)
            pressure = op.get("pressure", brush.get("pressure", 0.1))
            factor = np.clip(
                0.94 + bloom[rr] * pressure + dry * 0.04 + paper_grain * 0.04, 0.56, 1
            )
            t = coverage * alpha * factor * min(1, width)
            ink = np.array(op["nib"], np.float32) if closed else pigment
            target += (ink - target) * t[..., None]
    paint = np.minimum(1, np.max(np.abs(image - np.float32(paper)), axis=2) / 30)
    image += ((tooth * brush["grain"] + grain * 1.1) * (0.27 + 0.73 * paint))[..., None]
    output = np.clip(image + 0.5, 0, 255).astype(np.uint8)
    im = Image.fromarray(output)
    return im.resize((size, round(size * ah / aw)), Image.Resampling.LANCZOS).convert(
        "RGBA"
    )
