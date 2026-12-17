"""Mint scumbles, ridged yellow strokes and wine-dark drawing."""

import cv2 as cv
import numpy as np
from .expressive import optical, ramp, flat
from .oil_marks import drag, slip

title = "向日葵"
version = "2.0"
accents = "350b1a 780b22 b03e19 e77b22 ffbe19 fff04a fff6b4 214332 526232 82bb9c b1efdb fff9dd"


def ridges(p, plan, angle, mask):
    """Bent, tapering impasto. Cut a dark groove beside each loaded ridge."""
    w, h = p.size
    r = p.rng
    count = int(17300 * h / w)
    x, y = r.integers(w, size=count), r.integers(h, size=count)
    a = angle[y, x] + r.normal(0, 0.23, count)
    t = np.linspace(-0.5, 0.5, 11)[None, :, None]
    axis = np.stack([np.cos(a), np.sin(a)], 1)[:, None, :]
    normal = axis[:, :, ::-1] * [-1, 1]
    length = r.uniform(11, 43, (count, 1, 1)) * p.u
    arc = r.uniform(-0.21, 0.21, (count, 1, 1)) * length
    # Long, turned strokes on organic forms and short, blocky ones on flat planes.
    slab = (p.sky | p.water | (p.s == 9) | (p.s == 4))[y, x]
    arc[slab] *= 0.21
    length[slab] *= 0.83
    mid = (
        np.stack([x, y], 1)[:, None, :]
        + length * t * axis
        + (1 - 4 * t * t) * arc * normal
    )
    spread = (
        normal
        * r.uniform(1.3, 4.2, (count, 1, 1))
        * p.u
        * (1 - 4 * t * t) ** np.where(slab[:, None, None], 0.16, 0.76)
    )
    shape = np.rint(np.concatenate([mid + spread, (mid - spread)[:, ::-1]], 1)).astype(
        "int32"
    )
    furrow = np.rint(mid + 0.77 * spread).astype("int32")
    glint = np.rint(mid - 0.37 * spread).astype("int32")
    load = (
        plan[y, x]
        + r.normal(size=(count, 1)) * [20, 25, 8]
        + r.normal(size=(count, 1)) * [11, -13, -8]
    )
    out = plan.clip(0, 255).astype("uint8")
    owner = p.s.copy()
    relief = np.zeros((h, w), np.uint8)
    height = r.integers(105, 235, size=count)
    spine = np.rint(mid).astype("int32")
    use = np.flatnonzero(mask[y, x])
    for i in use:
        cv.fillPoly(out, [shape[i]], load[i].clip(0, 255).tolist(), cv.LINE_AA)
        cv.fillPoly(owner, [shape[i]], int(p.s[y[i], x[i]]))
        cv.fillPoly(relief, [shape[i]], int(height[i] * 0.58), cv.LINE_AA)
        for path, factor in ((spine, 1.0), (furrow, 0.23), (glint, 0.85)):
            cv.polylines(
                relief,
                [path[i, 1:-1]],
                False,
                int(height[i] * factor),
                max(1, round(1.3 * p.u)),
                cv.LINE_AA,
            )
        for path, shade in [(furrow, [-33, -28, -12]), (glint, [23, 21, 11])]:
            cv.polylines(
                out,
                [path[i, 1:-1]],
                False,
                (load[i] + shade).clip(0, 255).tolist(),
                max(1, round(p.u)),
                cv.LINE_AA,
            )
    # Raking light catches only the upper side of each raised stroke.
    z = cv.GaussianBlur(relief.astype("f") / 255, (0, 0), max(0.46, 0.56 * p.u))
    dy, dx = np.gradient(z)
    shade = 49 * np.tanh((dx * 0.85 + dy) * p.u * 3.1)
    paint = out.astype("f") + shade[..., None] * np.float32([1, 0.93, 0.63])
    amount = np.where(p.sky, 0.26, np.where((p.s == 9) | p.water, 0.45, 0.89))
    p.passes.append(dict(ridged_marks=len(use), relief=True))
    # Constrain high contrast strokes on adjacent planes of the same material.
    amount *= np.clip(1.5 - np.max(np.abs(paint - plan), axis=2) / 105, 0.16, 1)
    return optical(plan, paint, amount * mask * (owner == p.s))


def paint(p):
    s, v = p.s, p.val
    n = p.noise(9, 7)
    grain = p.noise(35, 29)
    t = v + 0.055 * n + 0.034 * grain
    r, g, b = p.rgb.transpose(2, 0, 1)
    gold = "300b1b 771429 b54e1c e59520 f8ca25 fff477 fff6cf"
    leaf = "1a2420 353d24 60632a 9a9a49 bfd887 e2edbd"
    c = ramp(t, gold)
    cool = (g >= r) & (g > b)
    c[cool] = ramp(t[cool], leaf)
    c[p.sky] = ramp(
        (0.62 + 0.073 * n + 0.036 * grain)[p.sky], "548472 86bea2 ace6d1 c8f6e5 e3f4ca"
    )
    c[p.water] = ramp(t[p.water], "163d31 4e8169 9fc8a3 cef1c9 fbe78c")
    ground = s == 9
    c[ground] = ramp(
        (0.18 + 0.68 * t)[ground], "733622 aa5621 d59331 f3c73a f8de61 ffe4a4"
    )
    veg = s == 3
    c[veg] = ramp(t[veg], "242c1c 444925 777a2f b49d2d f9c324 ffe371")
    structure = s == 4
    c[structure] = ramp(
        t[structure], "29221f 583225 91632c d89c38 f4cd4a fef47a fff8c1"
    )
    fig = s == 5
    c[fig] = ramp(v[fig], "300f1d 7c3826 ce8955 f3c788 fff4cb fffee9")
    cloth = s == 7
    red = cloth & (r > g + 40)
    # Earth reds collect in small accents. Broad lit cloth keeps a cadmium midtone.
    c[red] = ramp((v + 0.07 * n)[red], "320819 700b21 b13517 e77a1c f2bb27 ffe55e")
    c[fig & (r > g + 32) & (b < 0.42 * r)] = ramp(
        v[fig & (r > g + 32) & (b < 0.42 * r)], "481320 963623 dc731f f5ae1b ffe569"
    )
    c[p.lights] = [255, 245, 135]
    c[p.graphics] = p.rgb[p.graphics]
    if flat.get():
        return c
    a = p.direction.copy()
    broad = p.sky | ground | p.water
    a[p.sky] = np.where(n[p.sky] > 0.18, 0, 1.57) + grain[p.sky] * 0.1
    a[ground | p.water] = (0.13 * grain)[ground | p.water]
    a[veg] += 1.07
    a[structure] = np.where(n[structure] > 0.32, 0, 1.57) + 0.15 * grain[structure]
    a[cloth] += 0.34 * n[cloth]
    b = drag(p, c, a, 32, 8, 1.65, 0.12, 12, [12, 6, -7])
    b = optical(
        c,
        b,
        np.clip(1 - np.max(abs(b - c), axis=2) / 90, 0.06, 1)
        * 0.55
        * np.clip(p.dist / 5, 0, 1),
    )
    thick = ~(broad | p.graphics)
    b = ridges(p, b, a, ~p.graphics)
    d = drag(p, b, a, 12, 2.2, 1.2, 0.28, 23, [12, 9, -6], thick)
    b = optical(b, d, 0.21 * thick)
    b = optical(b, c, 0.5 * fig + 0.13 * cloth)
    b = slip(p, b, 0.53)
    b = optical(b, c, 0.74 * np.exp(-p.dist / 1.3))
    ink = np.where(
        (cool | veg)[..., None], np.float32([36, 49, 29]), np.float32([98, 21, 23])
    )
    depth = np.where(fig | cloth, 0.92, 0.67)
    b = optical(b, ink, depth * np.exp(-p.dist / 0.8))
    b += (p.paper * 3.5)[..., None]
    b[p.graphics] = p.rgb[p.graphics]
    return b
