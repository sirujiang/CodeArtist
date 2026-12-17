"""Value planning for a room, a sunset glaze and a paper nocturne."""

import math

import cv2
import numpy as np
from PIL import Image, ImageDraw

from ..core.contracts import seed_for


def blur(a, r):
    return cv2.GaussianBlur(a, (0, 0), max(0.5, r))


def mix(a, b, f):
    return a + (b - a) * f[..., None]


def sources(ops, owners, labels):
    """Return the visible cores of authored light regions, excluding lines."""
    h, w = labels.shape
    ys, xs = np.nonzero(labels == 10)
    if not len(xs):
        return []
    ids = owners[ys, xs]
    result = []
    for i in np.unique(ids):
        op = ops[i - 1]
        if op["kind"] == "stroke" or not op["appearance"].get("emission"):
            continue
        pick = ids == i
        x, y = xs[pick], ys[pick]
        if len(x) > w * h * 0.07:
            continue
        result.append(
            (op["id"], float(x.mean()), float(y.mean()), math.sqrt(len(x) / math.pi))
        )
    return result


def plan(rgb, labels, style, broad, small, lights):
    h, w = labels.shape
    u = w / 960
    sky, water, leaf, wall, body, metal, cloth, food, floor, light, glass, _ink = [
        labels == i for i in range(1, 13)
    ]
    luma = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    if style == "garybunt":
        # Cool plaster, warm worn wood and chalky reflected light on linen.
        shape = body | metal | food | glass | cloth
        shadow = blur(shape.astype(np.float32), 7 * u)
        shadow = cv2.warpAffine(
            shadow, np.float32([[1, 0, 8 * u], [0, 1, 11 * u]]), (w, h)
        )
        target = mix(rgb, np.float32([40, 28, 29]), floor * 0.48)
        target = mix(target, np.float32([158, 174, 196]), (sky | water) * 0.32)
        target = mix(target, np.float32([238, 220, 186]), (cloth | body) * 0.13)
        target = mix(target, np.float32([45, 39, 45]), shadow * (~shape) * 0.53)
        target += (broad * 0.75 + small * 0.47)[..., None] * np.float32([13, 11, 9])
        target += np.clip((luma - 120) / 96, -1, 1)[..., None] * np.float32([12, 9, 5])
        return target, np.where(floor, 0.03, 1.38) + 0.19 * broad
    if style == "riona":
        target = rgb.copy()
        if sky.any():
            rows = np.flatnonzero(sky.sum(axis=1) > w * 0.04)
            if len(rows):
                t = np.clip((np.arange(h) - rows[0]) / max(1, rows[-1] - rows[0]), 0, 1)
                stops = [0, 0.32, 0.57, 0.72, 0.89, 1]
                pigments = np.float32(
                    [
                        [36, 82, 99],
                        [98, 153, 165],
                        [176, 202, 193],
                        [249, 220, 148],
                        [246, 147, 87],
                        [189, 77, 58],
                    ]
                )
                lab = cv2.cvtColor(pigments[None] / 255, cv2.COLOR_RGB2LAB)[0]
                ramp = np.stack([np.interp(t, stops, c) for c in lab.T], axis=-1)
                grad = cv2.cvtColor(np.float32(ramp[:, None]), cv2.COLOR_LAB2RGB) * 255
                target = mix(target, grad, sky * 0.92)
        target = mix(target, np.float32([61, 25, 40]), (floor | wall) * 0.37)
        target = mix(target, np.float32([91, 45, 55]), water * 0.34)
        target = mix(target, blur(target, 3.5 * u), (wall | floor | leaf) * 0.58)
        target += (broad * 3 + small)[..., None]
        return target, 0.05 * broad
    # Reserve the clearest warm light for actual luminous surfaces.
    air = np.float32([59, 101, 116])
    target = mix(rgb, air, (sky | water) * 0.76)
    target = mix(
        target,
        np.float32([20, 48, 53]),
        (leaf | floor | wall) * (0.62 if lights else 0.45),
    )
    figure = body | cloth | metal | food | glass
    target = mix(target, np.float32([23, 52, 61]), figure * (0.49 if lights else 0.34))
    target = mix(target, np.float32([46, 76, 81]), wall * (0.18 if lights else 0.06))
    target += (broad * 6 + small * 3)[..., None]
    y, x = np.ogrid[:h, :w]
    glow = np.zeros((h, w), np.float32)
    for _, cx, cy, r in sorted(lights, key=lambda item: -item[3])[:12]:
        radius = max(6 * u, r)
        reach = round(8 * radius)
        x0, x1 = max(0, int(cx) - reach), min(w, int(cx) + reach + 1)
        y0, y1 = max(0, int(cy) - reach), min(h, int(cy) + reach + 1)
        d = ((x[:, x0:x1] - cx) ** 2 + (y[y0:y1] - cy) ** 2) / radius**2
        region = glow[y0:y1, x0:x1]
        np.maximum(region, 0.53 * np.exp(-d / 12) + 0.25 * np.exp(-d / 2), out=region)
    target = mix(target, np.float32([229, 212, 93]), glow)
    target = mix(target, np.float32([254, 231, 100]), (light & (luma > 110)) * 0.71)
    return target, 0.22 * small + 0.28 * broad


def accents(rgb, style, lights, labels, owners, ops, seed, src):
    h, w = labels.shape
    unit = w / 960
    if style == "garybunt":
        # Reassert the fine marks of explicitly decorated surfaces.
        decorated = np.array(
            [False] + ["pattern_surface" in op.get("options", {}) for op in ops]
        )
        mask = decorated[owners]
        delta = src - blur(src, 4 * unit)
        # Deepen the red and olive notes already laid by the motif brush.
        rose = mask & (src[..., 0] > src[..., 1] * 1.09)
        pigment = rgb + delta * (mask * 0.74)[..., None]
        return mix(pigment, np.float32([113, 40, 52]), rose * 0.34)
    im = Image.fromarray(np.uint8(rgb.clip(0, 255)))
    draw = ImageDraw.Draw(im, "RGBA")
    if style == "riona":
        # Place the discs at real light shapes and along emissive line work.
        for index, op in enumerate(ops, 1):
            if op["kind"] != "stroke" or not op["appearance"].get("emission"):
                continue
            pts = op.get("points", [])
            if len(pts) < 2:
                continue
            x, y = np.asarray(pts)[len(pts) // 2] * [w, h]
            if 0 <= x < w and 0 <= y < h and owners[int(y), int(x)] == index:
                lights.append((op["id"], x, y, 4 * unit))
        for name, x, y, r in lights:
            rng = np.random.default_rng(seed_for(seed, name))
            rad = min(19 * unit, max(r * 0.88, unit * rng.uniform(3, 9)))
            c = tuple(int(v) for v in src[int(y), int(x)])
            for scale, alpha in [(2.1, 28), (1.45, 42), (1, 112)]:
                a = rad * scale
                draw.ellipse((x - a, y - a, x + a, y + a), fill=c + (alpha,))
            draw.arc(
                (x - rad, y - rad, x + rad, y + rad),
                25,
                237,
                fill=(255, 229, 181, 157),
                width=max(1, round(unit)),
            )
    else:
        for name, x, y, r in sorted(lights, key=lambda item: -item[3])[:6]:
            rng = np.random.default_rng(seed_for(seed, name))
            col = np.flatnonzero((labels[:, int(x)] == 2) & (np.arange(h) > y))
            if not len(col):
                continue
            for j in range(34):
                t = rng.random()
                py = int(col[0] + t * min(col[-1] - col[0], r * 8))
                px = int(x + rng.normal(0, r * (0.32 + 0.43 * t)))
                if 0 <= px < w and labels[py, px] == 2:
                    le = rng.uniform(0.16, 0.96) * r
                    draw.line(
                        (px - le, py, px + le, py),
                        fill=(247, 228, 145, round(175 * (1 - t))),
                        width=max(1, round(unit)),
                    )
    return np.asarray(im, dtype=np.float32)
