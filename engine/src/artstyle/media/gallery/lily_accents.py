"""Selective edge accents and directional colour on visible surfaces."""

import math
import cv2
import numpy as np


def lay(canvas, ids, index, pts, width, color, rng, paper, strength):
    """Pressure-shaped ribbon with tapered ends and a broken, two-tone edge."""
    h, w = ids.shape
    pad = int(width + 4)
    l, t = np.maximum(np.floor(pts.min(0)).astype(int) - pad, 0)
    r, b = np.minimum(np.ceil(pts.max(0)).astype(int) + pad, [w, h])
    if r <= l or b <= t:
        return
    path = pts - [l, t]
    tangent = np.gradient(path, axis=0)
    n = np.column_stack((-tangent[:, 1], tangent[:, 0]))
    n /= np.maximum(0.1, np.linalg.norm(n, axis=1, keepdims=True))
    u = np.linspace(0, 1, len(path))
    radius = width * 0.52 * (0.06 + np.sin(u * math.pi) ** 0.65) * (1.25 - 0.56 * u)
    path += n * (width * 0.12 * np.sin(u * 7 + rng.uniform(0, 6)))[:, None]
    local = (ids[t:b, l:r] == index).astype("uint8")
    if not local.any():
        return
    reach = max(1, round(width * 0.29))
    visible = cv2.dilate(local, np.ones((2 * reach + 1,) * 2, "uint8"))
    grain = np.clip(0.86 + paper[t:b, l:r] * 0.19, 0, 1) * visible
    patch = canvas[t:b, l:r]
    mask = np.zeros(local.shape, np.uint8)
    for lo, hi, tint, amount in [
        (-1, 1, 0, 1),
        (-0.86, -0.36, 23, 0.61),
        (0.54, 0.89, -15, 0.49),
    ]:
        if width < 2 and lo != -1:
            break
        sides = [
            path + n * (radius * (v + rng.normal(0, 0.08, len(path))))[:, None]
            for v in (lo, hi)
        ]
        poly = np.vstack((sides[0], sides[1][::-1]))
        mask.fill(0)
        cv2.fillPoly(
            mask, [np.int32(np.rint(poly * 16))], 255, lineType=cv2.LINE_AA, shift=4
        )
        alpha = mask * grain * (strength * amount / 255)
        patch += (color + tint - patch) * alpha[:, :, None]


def refine(canvas, ids, ops, pigments, scale, paper, seed):
    rng = np.random.default_rng(seed + 194)
    h, w = ids.shape
    areas = np.bincount(ids.ravel(), minlength=len(ops) + 1)
    counts = dict(water=0, leaves=0, flowers=0, linear=0, structure=0)
    for i, op in enumerate(ops, 1):
        if not areas[i] or len(op.get("points", [])) < 2:
            continue
        pts = np.float32(op["points"]) * [w, h]
        color = pigments[i]
        surface = op.get("appearance", {}).get("surface")
        width, height = np.ptp(pts, axis=0)
        center = pts.mean(0)
        near = np.clip(center[1] / h, 0, 1)

        def stroke(path, weight, c, opacity):
            if surface == "vegetation" and op["kind"] == "fill":
                opacity *= min(1, 0.32 + 0.82 * near)
            lay(canvas, ids, i, path, max(1.1, weight * scale), c, rng, paper, opacity)

        def sweep(a, b, amount):
            u = np.linspace(0, 1, 18)[:, None]
            return a * (1 - u) + b * u + np.sin(u * math.pi) * amount

        if op["kind"] == "stroke":
            # Follow the original curve with a separate load on each side.
            n = max(14, len(pts) * 4)
            k = np.arange(len(pts))
            path = np.column_stack(
                [np.interp(np.linspace(0, k[-1], n), k, z) for z in pts.T]
            )
            thick = min(op.get("width", 4) * w / 1000 / scale, 8)
            if surface == "vegetation" and height > 80 * scale:
                # Smooth angular joints. Lift and reload the tip along a long stem.
                for _ in range(5):
                    path[1:-1] = 0.25 * path[:-2] + 0.5 * path[1:-1] + 0.25 * path[2:]
                start = 0
                while start < n - 3:
                    end = min(n, start + int(rng.integers(15, 39)))
                    stroke(
                        path[start:end],
                        thick * rng.uniform(0.38, 0.91),
                        color + [-13, -6, -5],
                        rng.uniform(0.54, 0.89),
                    )
                    start = end - 2
                counts["linear"] += 1
                continue
            stroke(path, thick * 0.88, color + [-10, -7, -4], 0.77)
            if thick > 3:
                stroke(
                    path[: int(n * 0.78)] + [scale * thick * 0.35, 0],
                    thick * 0.37,
                    color + [39, 36, 18],
                    0.54,
                )
            counts["linear"] += 1
        elif surface == "water" and width > 26 * scale and width > height * 1.9:
            for j in range(2):
                start = center + [
                    -width * rng.uniform(0.26, 0.5),
                    height * rng.uniform(-0.32, 0.35),
                ]
                end = start + [
                    width * rng.uniform(0.42, 0.94),
                    rng.normal(0, 3 * scale),
                ]
                c = color + ([28, 23, 11] if j else [-24, -19, -7])
                stroke(
                    sweep(start, end, [0, rng.normal(0, scale * 3)]),
                    rng.uniform(2, 6),
                    c,
                    0.58,
                )
            counts["water"] += 1
        elif surface == "vegetation" and color[0] > color[1] + 18:
            # Small warm forms have dark throats and a cool rim.
            base = pts[np.argmax(pts[:, 1])]
            tip = pts[np.argmin(pts[:, 1])]
            weight = min(10, max(2, width / scale * 0.53))
            stroke(
                sweep(base, tip, [width * 0.13, 0]), weight, color + [14, -6, 6], 0.96
            )
            stroke(
                sweep(center, tip, [width * 0.13, 0]),
                weight * 0.51,
                color + [39, 31, 27],
                0.93,
            )
            counts["flowers"] += 1
        elif surface == "vegetation" and len(pts) > 15 and width > height * 1.55:
            # Use part of a visible arc rather than outlining the whole leaf.
            for light in (False, True):
                idx = np.argmin(pts[:, 1]) if light else np.argmax(pts[:, 1])
                span = rng.integers(5, 11)
                start = idx - rng.integers(1, span)
                path = np.roll(pts, -start, axis=0)[:span]
                tint = [33, 32, 3] if light else [-51, -41, -17]
                stroke(path, rng.uniform(2, 5) * (near + 0.55), color + tint, 0.83)
            counts["leaves"] += 1
        elif surface == "architecture" and len(pts) <= 8:
            for j, (a, b) in enumerate(zip(pts, np.roll(pts, -1, axis=0))):
                if np.linalg.norm(a - b) < 13 * scale:
                    continue
                tint = [19, 15, 7] if b[0] > a[0] else [-28, -23, -8]
                stroke(sweep(a, b, [0, scale * 1.4]), 2.6, color + tint, 0.7)
                counts["structure"] += 1
    return counts
