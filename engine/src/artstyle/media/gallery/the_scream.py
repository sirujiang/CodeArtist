"""Long tempera ribbons, broken charcoal edges and porous board."""

import numpy as np
import cv2 as cv
from .expressive import ramp, tangent, optical, flat

title = "呐喊 · The Scream"
accents = "fe5221 ffcd36 0c1422 194455 23656b e8cc92 762919 f4d8a5"


def paint(p):
    x, y, v, s = p.x, p.y, p.val, p.s
    m = p.noise(13, 10)
    f = y + 0.025 * np.sin(9 * x + 7 * y) + 0.013 * np.sin(16 * x - 10 * y) + 0.006 * m
    rgb = optical(
        ramp(v, "15100e 222534 614338 a98252 e2be7e ffdc9d"),
        p.rgb,
        0.56 * np.ones_like(x),
    )
    focal = (s == 5) | (s == 7) | (s == 8)
    rgb[focal] = np.clip(rgb[focal] * 1.17 + 5, 0, 255)
    a = p.direction.copy()
    if p.sky.any():
        yy = np.where(p.sky)[0]
        q = (f - yy.min() / p.size[0]) / max(0.15, np.ptp(yy) / p.size[0])
        warm = (
            0.48
            + 0.23 * np.sin(19 * q + 0.8)
            + 0.21 * np.sin(39 * q + 1)
            + 0.12 * np.cos(72 * q)
            + 0.09 * m
        )
        sky = ramp(warm, "932c20 ed441c ff622a f59746 ffc835 ffdc92")
        cool = np.exp(-(np.cos(q * 19 + 0.4) + 1) * 28) * np.clip(
            0.4 + 0.55 * np.sin(10 * x + q * 9), 0, 1
        )
        sky = optical(sky, np.float32([33, 99, 103]), cool)
        rgb[p.sky] = sky[p.sky]
        a[p.sky] = tangent(f)[p.sky]
    sea = p.water
    g = f + 0.015 * np.sin(10 * x + 13 * y) + 0.017 * np.sin(17 * y)
    rgb[sea] = ramp(
        (0.37 + 0.15 * np.cos(119 * g) + 0.23 * np.sin(38 * g) + 0.25 * m)[sea],
        "141721 202a42 355b78 3d8684 d6a658 fbd780",
    )
    a[sea] = tangent(g)[sea]
    rgb[s == 3] = ramp(v[s == 3], "121315 172130 263446 3a5358 968057")
    rgb[p.lights] = ramp(v[p.lights], "b64416 f89a2b ffed9e")
    rgb[s == 9] = ramp(v[s == 9], "121222 242732 354557 697675 be9b79")
    land = (s == 9) | (s == 3)
    grain_flow = np.sin(p.dist * 0.39 + 1.2 * m) + 0.6 * np.sin(p.dist * 0.86)
    grain_flow[s == 9] = (np.sin(185 * g + 1.8 * m) + 0.5 * np.cos(309 * g))[s == 9]
    rgb[land] += grain_flow[land, None] * np.float32([10, 13, 14])
    rgb[land] += np.maximum(0, m[land, None]) ** 1.5 * np.float32([19, 11, 4])
    if flat.get():
        return rgb
    rgb += m[..., None] * 7
    washes = p.strokes(rgb, a, 94, 9, 1.55, 0.058, 16)
    grain = p.strokes(rgb, a, 44, 2, 1, 0.08, 24)
    edge = np.exp(-p.dist / 2.5)
    col = 0.49 * rgb + 0.32 * washes + 0.19 * grain
    col = optical(col, rgb, np.where(p.graphics, 0.96, 0.42 * edge).astype("f"))
    col = optical(col, np.float32([30, 17, 17]), 0.54 * edge)
    # Contour echoes and uneven grain of exposed board.
    col += (np.sin(0.69 * p.dist) * np.exp(-p.dist / 12) * 10)[..., None]
    u = p.u
    dx = p.noise(24, 16) * 1.5 + p.noise(135, 84) * 0.5
    dy = p.noise(20, 18) * 1.8 + p.noise(138, 91) * 0.52
    strength = np.where(p.graphics, 0.14, 1).astype("f")
    col = cv.remap(
        col,
        x * p.size[0] + dx * u * strength,
        y * p.size[0] + dy * u * strength,
        cv.INTER_LINEAR,
        borderMode=cv.BORDER_REFLECT,
    )
    return col + (p.paper * 8 + p.noise(470, 280) * 4)[..., None]
