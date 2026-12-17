"""Broken cobalt oil, rotating flow around visible lights and broad wind eddies."""

import cv2 as cv
import numpy as np
from .expressive import ramp, tangent, optical, flat

title = "星月夜 · The Starry Night"
accents = "ffdb42 fff8c6 101739 254298 192d4d bfcfda 925732 376058 a58d59"


def paint(p):
    x, y, s, v = p.x, p.y, p.s, p.val
    u = p.u
    noise = p.noise(21, 16)
    body = ramp(v, "080d14 142137 254270 597cab 9ab0c6 e3e3b0")
    rgb = optical(
        body, p.rgb, np.where((s == 5) | (s == 7) | (s == 8), 0.77, 0.42).astype("f")
    )
    rgb[s == 3] = ramp(v[s == 3], "070908 14201b 1b3730 345263 7c997b")
    rgb[p.lights] = ramp(v[p.lights], "9c6013 e9ac0c ffd42f fff18b")
    focal = (s == 5) | (s == 7) | (s == 8)
    rgb[focal] = np.clip(rgb[focal] * 1.17 + 5, 0, 255)
    a = p.direction.copy()
    if p.sky.any():
        yy, xx = np.where(p.sky)
        depth = max(0.09, (yy.max() - yy.min()) / p.size[0])
        # Curl a traveling ribbon in the open sky, adapting its scale to visible area.
        X = x.copy()
        Y = y.copy()
        for k in range(max(1, min(4, round(0.8 / depth)))):
            cx = (
                xx.min()
                + np.ptp(xx)
                * (k + 0.46)
                / max(1, min(4, round(0.8 / depth)))
                / p.size[0]
            )
            cy = ((yy.min() + yy.max()) * 0.5 / p.size[0]) + p.rng.uniform(
                -0.11, 0.12
            ) * depth
            dx = X - cx
            dy = Y - cy
            theta = 6.4 * (-1) ** k * np.exp(-(dx * dx + dy * dy) / (0.37 * depth) ** 2)
            X = cx + dx * np.cos(theta) - dy * np.sin(theta)
            Y = cy + dx * np.sin(theta) + dy * np.cos(theta)
        f = (
            Y / depth
            + 0.115 * np.sin(10 * X + 0.6)
            + 0.051 * np.sin(19 * X - 1)
            + noise * 0.009
        )
        a[p.sky] = tangent(f)[p.sky]
        z = (
            0.16
            + 0.45 * (y - yy.min() / p.size[0]) / depth
            + 0.31 * np.exp(-(((f - 0.42) / 0.115) ** 2))
            + 0.19 * np.cos(f * 17)
            + noise * 0.046
        )
        sky = ramp(z, "101b52 1e308b 3255a8 507aba 8fb3d3 d7e3b9")
        n, labels, stats, centers = cv.connectedComponentsWithStats(np.uint8(p.lights))
        for i in np.argsort(-stats[1:, 4])[:24] + 1:
            cx, cy = centers[i] / p.size[0]
            radius = np.sqrt(stats[i, 4] / np.pi) / p.size[0]
            if radius < 0.003:
                continue
            dx = x - cx
            dy = y - cy
            d = np.hypot(dx, dy)
            region = (d < radius * 2.6 + 0.012) & p.sky
            q = d[region] / radius
            glow = np.exp(-np.maximum(0, q - 1) * 1.48)
            sky[region] = optical(
                sky[region], ramp(glow, "7197c8 d4e8b0 fff78b"), glow**0.58
            )
            a[region] = np.arctan2(dx[region], -dy[region]) + 0.12
            a[labels == i] = np.arctan2(dx[labels == i], -dy[labels == i])
        rgb[p.sky] = sky[p.sky]
    a[s == 9] = (0.12 * noise + 0.17 * np.sin(16 * x + 5 * y))[s == 9]
    a[p.water] = (0.15 * np.sin(18 * x) + 0.1 * noise)[p.water]
    a[(s == 3) & (p.dist > 10)] = (1.55 + 0.24 * noise)[(s == 3) & (p.dist > 10)]
    if flat.get():
        return rgb
    base = rgb + noise[..., None] * 6
    broad = p.strokes(base, a, 29, 4, 1.75, 0.145, 33)
    fine = p.strokes(0.56 * broad + 0.44 * base, a, 15, 1.9, 1.35, 0.175, 32)
    paint = 0.22 * base + 0.35 * broad + 0.43 * fine
    edge = np.exp(-p.dist / 1.8)
    paint = optical(paint, rgb, np.where(p.graphics, 0.94, 0.57 * edge).astype("f"))
    return paint * (1 - 0.28 * edge[..., None]) + p.paper[..., None] * 5
