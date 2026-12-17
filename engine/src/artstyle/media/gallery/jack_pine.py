"""Backlit northern landscape with interlocking horizontal paint bars."""

import cv2 as cv
import numpy as np
from .expressive import flat, optical, ramp
from .oil_marks import drag, slip, recover_edges

title = "杰克松"
version = "1.0"
accents = "201719 1a213f 284058 6b807a 92b385 e5a15d ffc073 a23b24 71312b c4ceb1 f3dbab"


def bars(p, c):
    w, h = p.size
    out = np.full(c.shape, 128, np.uint8)
    u = p.u
    rng = p.rng
    count = 0
    y = 0
    # Offset joints and slightly bowed edges expose the burnt ground.
    while y < h:
        depth = rng.uniform(4.8, 11) * u
        x = -rng.uniform(0, 56) * u
        while x < w:
            length = rng.uniform(23, 98) * u
            delta = rng.uniform(-1.6, 1.6) * u
            height = depth * rng.uniform(0.78, 1.21)
            edge = np.array(
                [[x, y], [x + length * 0.42, y + delta], [x + length, y + delta * 0.53]]
            )
            tail = edge[::-1] + [rng.uniform(-3, 3) * u, height]
            poly = np.rint(np.concatenate([edge, tail])).astype("int32")
            tone = (
                128 + rng.normal() * np.float32([16, 5, -10]) + rng.normal() * 11
            ).clip(0, 255)
            cv.fillPoly(out, [poly], tone.tolist(), cv.LINE_AA)
            cv.polylines(
                out,
                [poly[:3]],
                False,
                tuple((tone - [17, 24, 21]).clip(0, 255)),
                max(1, round(u)),
                cv.LINE_AA,
            )
            x += length
            count += 1
        y += depth
    p.passes.append(dict(horizontal_bars=count))
    return c + (out.astype("f") - 128) * ((p.sky | p.water) * 0.81)[..., None]


def paint(p):
    s, v = p.s, p.val
    r, g, b = p.rgb.transpose(2, 0, 1)
    n = p.noise(9, 8)
    h = p.noise(15, 24)
    t = v + 0.048 * n + 0.03 * h
    c = ramp(t, "110f12 1c203a 293457 566471 849791 bbc6b7")
    warm = r > b + 21
    c[warm] = ramp(t[warm], "160e0e 3e1c1b 762e20 b8582a e49144 f9c985")
    if p.sky.any():
        horizon = max(0.001, np.quantile(p.y[p.sky], 0.987))
        sky = p.y / horizon + 0.024 * h + 0.014 * n
        c[p.sky] = ramp(
            sky[p.sky], "85847d 93948a aaa991 9ba585 9eb577 b5b868 f1b363 f6a35a"
        )
    c[p.water] = ramp(
        (0.3 + 0.34 * v + 0.11 * n + 0.045 * h)[p.water],
        "182031 384250 576566 78836c b39e70 d9b477",
    )
    ground = s == 9
    c[ground] = ramp(t[ground], "170f13 321921 623327 925436 77754b b49563")
    tree = s == 3
    c[tree] = ramp(t[tree], "100d0d 1a1315 28201d 393624 585635 9d8139")
    body = s == 5
    c[body] = ramp(t[body], "140e12 482820 996241 e0ae6d f5d59a fbe8bd")
    c[(s == 7) & warm] = ramp(v[(s == 7) & warm], "40181d 832d1b bd4a24 ee8843 ffcd88")
    c[p.lights] = [255, 190, 101]
    c[p.graphics] = p.rgb[p.graphics]
    if flat.get():
        return c
    a = p.direction.copy()
    horizontal = p.sky | p.water
    a[horizontal] = (0.035 * h)[horizontal]
    a[ground] = (0.32 * n)[ground]
    b = bars(p, c).astype("f")
    b = 0.59 * b + 0.41 * drag(
        p, b, a, 24, 5.4, 1.55, 0.19, 15, [17, 4, -10], ~horizontal
    )
    b = 0.71 * b + 0.29 * drag(p, b, a, 14, 2.3, 1.6, 0.12, 17, [23, 7, -13])
    # Pick up low warm light along upward-facing silhouettes.
    solid = np.float32(~horizontal & ~ground)
    dy = cv.Sobel(solid, cv.CV_32F, 0, 1)
    b = slip(p, b, 0.43)
    b = recover_edges(p, b, c, [21, 13, 17], 0.84)
    b = optical(b, np.float32([249, 168, 84]), np.clip(dy * 0.12, 0, 0.46) * solid)
    b += (p.paper * 4.6)[..., None]
    b[p.graphics] = p.rgb[p.graphics]
    return b
