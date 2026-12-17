"""Interwoven blade strokes and folded violet accents over rust earth."""

import numpy as np
import cv2 as cv
from .expressive import flat, optical, ramp
from .oil_marks import drag, slip, recover_edges, pigment_planes

title = "鸢尾花"
version = "2.0"
accents = "151e4b 243886 364ba4 6268b5 878ed2 15384a 338676 82c1a1 c7d271 d89c26 b4542b f8f3d9"


def blades(p, c, angle, mask):
    r = p.rng
    w, h = p.size
    out = c.clip(0, 255).astype("uint8")
    t = np.linspace(0, 1, 15)
    count = 0
    for x, y in r.integers([w, h], size=(int(4100 * h / w), 2)):
        if not mask[y, x]:
            continue
        a = angle[y, x] + r.normal(0, 0.19)
        d = np.array([np.cos(a), np.sin(a)])
        perp = d[::-1] * [-1, 1]
        L = r.uniform(26, 86) * p.u
        sway = r.uniform(-0.21, 0.21) * L
        mid = (
            [x, y]
            + (t[:, None] - 0.5) * L * d
            + np.sin(t[:, None] * np.pi) * sway * perp
        )
        width = L * r.uniform(0.035, 0.104) * (np.sin(t * np.pi) ** 0.84)
        strip = width[:, None] * perp
        poly = np.rint(np.concatenate([mid + strip, (mid - strip)[::-1]])).astype(
            "int32"
        )
        tone = (c[y, x] + r.normal() * np.array([26, 19, -6])).clip(0, 255)
        cv.fillPoly(out, [poly], tuple(tone), cv.LINE_AA)
        cv.polylines(
            out, [poly[:15]], False, (23, 48, 72), max(1, round(p.u)), cv.LINE_AA
        )
        cv.polylines(
            out,
            [np.rint(mid - 0.58 * strip).astype("int32")],
            False,
            tuple((tone + [46, 46, 21]).clip(0, 255)),
            max(1, round(p.u)),
            cv.LINE_AA,
        )
        count += 1
    p.passes.append(dict(curved_blades=count))
    return optical(c, out.astype("f"), mask * 0.88)


def paint(p):
    s, v = p.s, p.val
    n = p.noise(10, 8)
    small = p.noise(37, 27)
    t = v + 0.06 * n + 0.03 * small
    r, g, b = p.rgb.transpose(2, 0, 1)
    iris = "10162f 19265d 2e4498 546aba 999ed2 f3eed5"
    leaf = "102934 204b43 418772 84b696 b9cd70 ebdfa1"
    earth = "261f28 663228 a75837 c48a59 e6bc76 fdf4cc"
    c = ramp(t, iris)
    veg = s == 3
    ground = s == 9
    warm = (r > b + 25) & (r > g + 12)
    c[warm] = ramp(t[warm], earth)
    c[veg] = ramp(t[veg], leaf)
    area = np.bincount(p.ids.ravel())[p.ids] / v.size
    stroke = np.asarray([False] + [o["kind"] == "stroke" for o in p.ops])[p.ids]
    bloom = veg & (area < 0.00065) & ~stroke
    c[bloom] = ramp((0.51 + 0.18 * n + 0.1 * small)[bloom], iris)
    c[bloom & (v > 0.86)] = [244, 239, 208]
    c[ground] = ramp(t[ground], earth)
    # A patch of small plant marks influences nearby earth, without recolouring paving.
    radius = max(1, int(95 * p.u))
    cover = cv.boxFilter(np.float32(veg), -1, (radius * 2 + 1, radius * 2 + 1))
    cover = cv.blur(cover, (radius, radius))
    cool = np.clip((g - r) / 30, 0, 1)
    growth = (
        np.clip(cover * 6 + 0.7 * cool + 0.13 * n + 0.07 * small - 0.12, 0, 1) * ground
    )
    stone = np.asarray(
        [False]
        + [
            o.get("appearance", {}).get("material")
            in ("stone", "brick", "concrete", "wood")
            for o in p.ops
        ]
    )[p.ids]
    growth[stone] = 0
    growth *= np.clip((0.76 - v) * 7, 0, 1)
    c = optical(c, ramp(0.12 + 0.78 * v + 0.10 * n + 0.04 * small, leaf), growth)
    c[(s == 4) & warm] = ramp(t[(s == 4) & warm], "152629 35564a 648d71 9cb882 e8cb83")
    figure = (s == 5) | (s == 7)
    # Preserve warm/cool distinctions even when two costumes share a value.
    cloth = s == 7
    c[cloth] = ramp((v + 0.04 * n)[cloth], "101637 242879 4253b6 7889d6 c1c9ea fff6d2")
    c[cloth & warm] = ramp(v[cloth & warm], "411d2a 942c1a cf5624 f29e36 ffdfa1 fff4cf")
    green = cloth & (g > r + 12) & (g > b)
    c[green] = ramp(v[green], "0a2d2b 10504a 268470 68bba0 c2d391 fdf4d3")
    skin = s == 5
    c[skin] = ramp(v[skin], "312238 775040 c48b5e f0c891 fff0c8 fffbe2")
    c[skin & warm] = ramp(v[skin & warm], "4a2626 a25328 e48625 f9bc49 ffdf96 fff6da")
    c[p.sky] = ramp(
        (0.52 + 0.12 * n - 0.26 * p.y)[p.sky], "203e3b 497348 8da64b b9bf6c dfc174"
    )
    c[p.water] = ramp(t[p.water], "18304f 245761 5da08d a5c5a5 dce4a9")
    c[p.lights] = [255, 200, 59]
    c[p.graphics] = p.rgb[p.graphics]
    c = pigment_planes(p, c, [22, 13, -10], [-6, -11, 18], 0.24)
    # Reduce competing background contrast only where characters are present.
    from .expressive import blur

    focus = np.clip(blur(figure.astype("f"), 36 * p.u) * 3.0, 0, 1)
    back = ~(figure | p.graphics)
    c = optical(c, np.float32([64, 83, 85]), focus * back * 0.39)
    if flat.get():
        return c
    a = p.direction.copy()
    a[ground | p.water] = (0.13 + 0.23 * n)[ground | p.water]
    a[p.sky] = (-0.42 + 0.48 * n)[p.sky]
    foliage = (veg & ~bloom) | p.water
    foliage |= growth > 0.46
    a[foliage & ~p.water] = (-1.48 + 0.43 * n + 0.15 * small)[foliage & ~p.water]
    base = 0.5 * c + 0.5 * drag(p, c, a, 29, 7, 1.72, 0.31, 22, [21, 7, -17])
    base = blades(p, base, a, foliage)
    broken = drag(p, base, a, 12, 2.8, 1.5, 0.39, 28, [24, 13, -12])
    base = 0.52 * base + 0.48 * broken
    crease = np.exp(-(((p.dist - 3.9) / 1.14) ** 2)) * np.clip(
        0.33 + 0.33 * small, 0, 0.8
    )
    base = optical(base, np.float32([19, 35, 76]), crease * (1 - focus))
    base = optical(base, c, figure * 0.56)
    base = slip(p, base, 0.52)
    base = recover_edges(p, base, c, [11, 23, 53], 0.91)
    # Separate dark cloth from dark surroundings with a directional paint ridge.
    dist = cv.distanceTransform(figure.astype("uint8"), cv.DIST_L2, 5) / p.u
    dy, dx = np.gradient(blur(dist, 1.7 * p.u))
    rim = np.exp(-(((dist - 2.45) / 1.14) ** 2)) * np.clip(
        0.24 + 0.32 * dx + 0.34 * dy + 0.1 * small, 0, 0.77
    )
    base = optical(base, np.float32([255, 223, 136]), rim * figure)
    base[p.graphics] = p.rgb[p.graphics]
    return base + (p.paper * 4)[..., None]
