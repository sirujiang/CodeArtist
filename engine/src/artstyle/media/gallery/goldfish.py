"""Broad gouache-like colour masses with broken, double-loaded edges."""

import numpy as np
from .expressive import flat, optical, ramp
from .oil_marks import drag, recover_edges, slip

title = "金鱼"
version = "1.0"
accents = "ef3913 ff6931 fcab28 123630 016e58 009369 112621 e9a3af ffecc0 fdf2df 922759"


def paint(p):
    s, v = p.s, p.val
    n = p.noise(9, 8)
    grain = p.noise(37, 29)
    red, green, blue = p.rgb.transpose(2, 0, 1)
    warm = (red > green + 28) & (green < 155)
    cool = green > red + 13
    t = v + 0.038 * n + 0.024 * grain
    c = ramp(t, "101913 26271f 605346 b27b75 e6b39c fff2d8")

    def put(mask, tone, colors):
        c[mask] = ramp(tone[mask], colors)

    put(cool | (s == 3), t, "0b2119 0b4932 008157 36aa48 97c641 c9dfa3")
    put(warm, t, "41151b 962326 ea330c ff6322 fcb040 f9e6a0")
    put(
        p.sky,
        0.59 + 0.10 * n + 0.042 * grain - 0.19 * p.y,
        "a3456c c47488 e1a1a1 eebcaf f6d8bc",
    )
    put(warm & (s == 4), t, "291f1e 64353b ad525c d78d90 e9b797 fff1c4")
    put((s == 5) & warm, t, "2b1d18 864030 cf6a2c f4ae68 ffebbe")
    put(p.water, t, "0a372b 117053 49ad83 a8ce98 e5db89")
    put(s == 9, t, "151914 252522 413936 a06d75 d29e99 f7cdb7")
    put((s == 7) & ~warm, t, "091712 05382c 007953 2aa66f 9fcd73 ffe4ac")
    put((s == 7) & warm, t, "43122a a1163d e92e0b ff6221 ffb64a fff1c3")
    put((s == 4) & ~warm & (v < 0.49), t, "121711 21251f 143d2f 16644f 338760")
    foliage = np.clip((s == 3).mean() * 12, 0, 1)
    c = optical(
        c, ramp(t, "10191a 172c1d 196a40 66ac58 e3c990"), (s == 9) * foliage * 0.78
    )
    c[p.lights] = [255, 218, 92]
    c[p.graphics] = p.rgb[p.graphics]
    if flat.get():
        return c
    a = p.direction.copy()
    a[p.sky] = (0.65 + 0.4 * n)[p.sky]
    a[p.water] = (0.14 * n)[p.water]
    a[s == 9] = (1.3 + 0.38 * n)[s == 9]
    under = drag(p, c, a, 43, 11, 1.7, 0.27, 15, [19, -4, -10])
    b = 0.59 * c + 0.41 * under
    dry = drag(p, b, a, 23, 3.2, 1.24, 0.21, 21, [20, 4, -11])
    b = 0.58 * b + 0.42 * dry
    # Leave a fractured pale reserve just inside the painted silhouette.
    rim = np.exp(-(((p.dist - 2.65) / 1.05) ** 2)) * np.clip(
        0.45 + 0.45 * grain, 0, 0.9
    )
    b = optical(b, np.float32([249, 223, 182]), rim * (~p.sky))
    b = slip(p, b, 0.72)
    b = recover_edges(p, b, c, [20, 23, 17], 0.93)
    return b + (p.paper * 3.1)[..., None]
