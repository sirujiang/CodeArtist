"""Broken planes and a bevelled, loaded painting knife for Denis Krupchatnikov."""

import math
import numpy as np
import cv2


def planes(rgb, ids, ops, scale, warm, value, dist, blur, field):
    h, w = ids.shape
    areas = np.bincount(ids.ravel(), minlength=len(ops) + 1)
    back = areas[ids] > 0.18 * w * h
    semantic = np.array(
        [""] + [o.get("appearance", {}).get("surface", "") for o in ops]
    )[ids]
    backdrop = back | np.isin(semantic, ["sky", "water"])
    # Group large light masses and cast a cool shadow on the ground below them.
    neutral = back & (warm < 0.22) & ~np.isin(semantic, ["sky", "water"])
    solid = (~backdrop) & ((warm > 0.33) | (value > 199) | (value < 91))
    mask = cv2.morphologyEx(
        solid.astype("uint8"),
        cv2.MORPH_CLOSE,
        cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (max(3, int(13 * scale)),) * 2),
    )
    cast = np.zeros((h, w), "f")
    for offset in (7, 17, 31, 47):
        rolled = cv2.warpAffine(
            mask,
            np.float32([[1, 0, -offset * scale], [0, 1, offset * 0.44 * scale]]),
            (w, h),
        )
        cast += blur(rolled.astype("f"), offset * 0.31) / 4
    rgb -= neutral[:, :, None] * np.float32([19, 24, 24])
    rgb -= (cast * neutral)[:, :, None] * np.float32([94, 86, 54])
    # Keep white planes luminous and reserve bright white for the final touches.
    whites = (value > 202) & (warm < 0.28) & ~backdrop
    rgb += whites[:, :, None] * np.float32([13, 12, 6])
    rgb += (warm * (~backdrop))[:, :, None] * np.float32([4, -1, -5])
    # Low-frequency fluting on upright masses and independent turning planes.
    slope = field(14)
    facets = np.round(np.clip(field(20) * 0.7 + slope * 0.4, -1.8, 1.8) * 2) / 2
    form = (~backdrop) * np.clip(dist / 7, 0, 1)
    rgb += (facets * form * (7 + 7 * warm))[:, :, None] * np.float32([1, 1, 0.78])
    # Cool, slender objects need a reflected dark edge to stay legible on white.
    slender = (areas[ids] < 0.003 * w * h) & (value > 164) & (warm < 0.16) & ~backdrop
    rgb -= slender[:, :, None] * np.float32([40, 41, 32])
    # Colour temperature across broad planes, with violet reflected light
    # under the warm masses. Keep the brush random stream independent.
    temperature = np.tanh(field(5) * 0.85 + field(11) * 0.42)
    mineral = np.tanh(field(7))
    temperature *= np.where(backdrop, 0.33, 0.66)
    mineral *= np.where(backdrop, 0.29, 0.56)
    rgb += temperature[:, :, None] * np.float32([18, 1, -17])
    rgb += mineral[:, :, None] * np.float32([-3, 7, -2])
    rgb += (warm * ~backdrop)[:, :, None] * np.float32([4, 0, -3])
    shadow = np.clip((152 - rgb.mean(2)) / 75, 0, 1)
    rgb += shadow[:, :, None] * np.float32([-4, -3, 5])
    rgb += (whites * temperature)[:, :, None] * np.float32([3, 2, -4])
    return backdrop, cast * neutral, slope


def blade(canvas, x, y, a, length, width, paint, opacity):
    # Each pass pushes a raised lip of paint to one long edge. The broken
    # opposite edge lets the previous paint show through.
    c, s = math.cos(a), math.sin(a)
    rad = math.ceil(0.65 * (width + length))
    l, r = max(0, x - rad), min(canvas.w, x + rad + 1)
    t, b = max(0, y - rad), min(canvas.h, y + rad + 1)
    Y, X = np.ogrid[t:b, l:r]
    X, Y = np.float32(X - x), np.float32(Y - y)
    u = (X * c + Y * s) / length
    v = (Y * c - X * s) / width
    tooth = canvas.rng.normal(0, 0.035, 24).astype("f")[
        np.clip(((v + 0.5) * 24).astype(int), 0, 23)
    ]
    # Curved ribbon of oil, with striations running from heel to tip.
    v += canvas.rng.uniform(-0.55, 0.55) * (u * u - 0.10)
    grooves = np.clip((v + 0.5) * 15, 0, 14)
    flutes = np.interp(grooves, np.arange(16), canvas.rng.uniform(-1, 1, 16))
    lip = 0.43 - v - 0.09 * u - 0.49 * u * u + 0.012 * flutes
    margin = np.minimum.reduce(
        [
            lip,
            v + 0.43 + u * 0.13 + tooth - 0.45 * u * u,
            0.46 - u + 0.17 * v + tooth,
            0.47 + u - 0.35 * v - 0.79 * v * v + 0.5 * tooth,
        ]
    )
    alpha = np.clip(margin * width * 0.57, 0, 1) * np.clip(0.84 + v * 0.4 + tooth, 0, 1)
    patch = canvas.rgb[t:b, l:r]
    change = np.max(abs(canvas.guide[t:b, l:r] - paint), axis=2)
    alpha *= opacity * (0.09 + 0.91 * np.clip(1.65 - change / 56, 0, 1))
    # Suppress the end of an overloaded stroke as it leaves its value mass.
    alpha *= np.clip(1.16 - 1.4 * u * u - 0.65 * v * v, 0.25, 1)
    edge = canvas.ground[t:b, l:r]
    alpha *= 0.08 + 0.92 * (edge if canvas.ground[y, x] > 0.5 else 1 - edge)
    alpha *= 1 - 0.91 * edge * (1 - canvas.cast[t:b, l:r]) ** 2
    alpha[canvas.pools[t:b, l:r]] *= 0.08
    ridge = np.exp(-np.square((lip * width - 1.2) / 1.1))
    # Load a second pigment on the outside of the blade.
    streak = np.tanh(4 * v + flutes * 0.4)
    other = (
        np.float32([12, 5, -12])
        if paint[0] > paint[2] + 32
        else np.float32([-13, -3, 15])
    )
    oil = (
        paint
        + streak[:, :, None] * other * 0.42
        + (ridge * 2 + u * 5 + flutes * 3)[:, :, None]
    )
    patch += alpha[:, :, None] * (oil - patch)
    body = 1.4 + ridge * 1.35 + flutes * 0.29 - 0.6 * u
    height = canvas.relief[t:b, l:r]
    height += alpha * (body - height * 0.64)


def finish(canvas, ids, dist, angle, warm, value, backdrop, cast, slope, scale):
    rng = canvas.rng
    h, w = ids.shape
    cuts = 0
    canvas.ground = cv2.GaussianBlur(
        backdrop.astype("f"), (0, 0), max(0.65, scale * 2.7)
    )
    canvas.cast = cast
    canvas.relief = np.zeros_like(canvas.height)
    for size in [87, 44]:
        step = max(3, round(size * scale * 0.55))
        yy, xx = np.mgrid[:h:step, :w:step].reshape(2, -1)
        for j in rng.permutation(len(xx)):
            x, y = int(xx[j] + rng.integers(step)), int(yy[j] + rng.integers(step))
            if x >= w or y >= h or (backdrop[y, x] and cast[y, x] < 0.32):
                continue
            if dist[y, x] < size * 0.045 or (size < 50 and rng.random() < 0.46):
                continue
            light = warm[y, x]
            a = (
                angle[y, x]
                if dist[y, x] < size * 0.13
                else (1.53 if light > 0.32 else -0.35) + slope[y, x] * 0.18
            )
            a += rng.normal(0, 0.09)
            tint = rng.uniform(-16, 13)
            color = canvas.guide[y, x] + np.float32([tint, tint * 0.96, tint * 0.8])
            blade(
                canvas,
                x,
                y,
                a,
                size * scale * rng.uniform(0.7, 1.52),
                size * scale * rng.uniform(0.37, 0.74),
                color,
                0.91,
            )
            cuts += 1
    # Lose only selected stretches. Do not dissolve a whole contour.
    yy, xx = np.where((dist < 0.5) & ~backdrop & (slope > 0.53) & (value > 105))
    for j in rng.permutation(len(xx))[:: max(1, round(23 * scale))]:
        x, y = int(xx[j]), int(yy[j])
        a = angle[y, x] + rng.uniform(-0.6, 0.6)
        canvas.pull(
            x, y, a, scale * 40, scale * 15, canvas.rgb[y, x].copy(), 0.48, 0.45, 0.21
        )
    return cuts
