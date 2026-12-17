"""Collioure: scumbled flat brushes, exposed linen, coloured drawing."""

import numpy as np
import cv2 as cv
from .expressive import flat, optical, ramp
from .oil_marks import slip

title = "敞开的窗户，科利乌尔"
version = "2.0"
accents = "f6a5a0 f59db8 de3d25 92243a 202f66 176666 2c9997 76c7bf fac553 fff6df 182637 598641"


def brush(p, plan, angle, length, width, load, mask=None, scatter=0.11):
    """Drag a split, square-ended tuft. Both ends break at different depths."""
    w, h = p.size
    rng = p.rng
    n = int(w * h * load / (length * width * p.u**2))
    x, y = rng.integers(w, size=n), rng.integers(h, size=n)
    a = angle[y, x] + rng.normal(0, scatter, n)
    axis = np.stack([np.cos(a), np.sin(a)], 1)[:, None, :]
    side = axis[:, :, ::-1] * [-1, 1]
    center = np.stack([x, y], 1)[:, None, :]
    L = length * p.u * rng.uniform(0.46, 1.46, (n, 1, 1))
    W = width * p.u * rng.uniform(0.48, 1.32, (n, 1, 1))
    z = np.linspace(-0.5, 0.5, 11)[None, :, None]
    ends = []
    for sign in (-1, 1):
        rag = rng.uniform(-0.11, 0.09, (n, 11, 1)) + z * rng.normal(0, 0.12, (n, 1, 1))
        ends.append(
            center
            + axis * L * (sign * 0.46 + rag)
            + side * W * (z * rng.uniform(0.78, 1.2, (n, 1, 1)))
        )
    poly = np.rint(np.concatenate([ends[0], ends[1][:, ::-1]], 1)).astype("int32")
    pigment = (
        plan[y, x] + rng.normal(size=(n, 1)) * [19, -5, -7] + rng.normal(0, 12, (n, 1))
    )
    out = plan.clip(0, 255).astype("uint8")
    owner = p.s.copy()
    use = np.ones(n, bool) if mask is None else mask[y, x]
    for i in np.flatnonzero(use):
        col = pigment[i]
        cv.fillPoly(owner, [poly[i]], int(p.s[y[i], x[i]]))
        cv.fillPoly(out, [poly[i]], col.clip(0, 255).tolist(), cv.LINE_AA)
        if W[i, 0, 0] > 5:
            # Split hairs leave a few streaks of lighter or cooler paint.
            for k in (2, 8):
                start, end = poly[i, k], poly[i, 21 - k]
                cv.line(
                    out,
                    tuple(start),
                    tuple(end),
                    (col + [29, 27, 18] if k == 2 else col - [19, 10, 3])
                    .clip(0, 255)
                    .tolist(),
                    max(1, round(p.u)),
                    cv.LINE_AA,
                )
    p.passes.append(dict(flat_brush=int(use.sum()), length=length, width=width))
    return optical(plan, out.astype("f"), np.where(owner == p.s, 1, 0.035).astype("f"))


def paint(p):
    v, s = p.val, p.s
    r, g, b = p.rgb.transpose(2, 0, 1)
    n = p.noise(9, 7)
    dry = p.noise(63, 47)
    t = v + 0.033 * n
    rose = "462239 973146 df736e f4a4ac f6c6ba ffefdc"
    teal = "142836 15585b 238b8c 53aba4 9ad0bf f2ead7"
    blue = "17243b 283c62 4a6281 838ba1 c3bdc2 fcf6ea"
    warm = (r - b > 28) & (r - g > 13)
    cool = (g > r + 5) & (g > b - 15)
    c = ramp(t, blue)
    c[warm] = ramp(t[warm], rose)
    c[cool] = ramp(t[cool], teal)
    veg = s == 3
    c[veg] = ramp(t[veg], "0e3536 195445 658b48 9daf57 e7c05e f8eacb")
    ground = s == 9
    c[ground] = ramp(
        (0.25 + 0.66 * t)[ground], "294164 477e8b 92bdb9 f1c8bd eeb1b2 fde5cd"
    )
    c[ground & cool] = ramp(t[ground & cool], "193455 387674 6fb5ab bdd8ce f5dcce")
    c[p.sky] = ramp(
        (0.62 + 0.11 * n + 0.08 * dry)[p.sky], "7793ad a4c8c7 dedfde f4d9d7 fef7e9"
    )
    c[p.water] = ramp(
        (0.25 + 0.58 * t + 0.07 * n)[p.water],
        "19415b 55a1a2 b3d6ce f3d6cf f7b5af fff3e5",
    )
    # Keep neutrals near their chosen pigment. Only strong chroma earns vermilion.
    fig = s == 5
    cloth = s == 7
    native = p.rgb
    neutral = ramp(v, "232339 59536a 968384 cdb5a2 e9ddd0 fff9e9")
    c[fig] = (0.64 * native + 0.36 * neutral)[fig]
    ochre = fig & (r - b > 74) & (r > 174)
    ochre &= (g > r * 0.62) & (g > b + 42)
    c[ochre] = ramp(v[ochre], "722733 bb4129 de6939 ebaa49 fde0a3")
    c[cloth & warm] = ramp(v[cloth & warm], "542139 b52c36 e94631 ef846b f6baaa ffefdb")
    c[cloth & cool] = ramp(v[cloth & cool], "132e40 135b63 1c8789 58b8ac b5d8c5 fef6df")
    c[p.lights] = [255, 225, 139]
    c[p.graphics] = native[p.graphics]
    if flat.get():
        return c
    a = p.direction.copy()
    planes = p.sky | p.water | ground
    a[planes] = (0.075 * n)[planes]
    a[s == 4] = (1.57 + 0.055 * n)[s == 4]
    base = brush(p, c, a, 73, 17, 1.55)
    # Flat sweeps reveal the ground within a plane rather than around every object.
    paper = np.float32([255, 249, 236])
    reserve = np.clip(0.17 + 0.23 * dry + 0.16 * p.noise(190, 163), 0, 0.7)
    base = optical(base, paper, reserve * np.clip((v - 0.22) * 1.3, 0, 1))
    base = optical(
        c,
        base,
        np.where(fig | cloth, 0.23, 0.61).astype("f")
        * (1 - 0.83 * np.exp(-p.dist / 2)),
    )
    field = planes | veg
    dabs = base.copy()
    z = p.noise(27, 59)
    dabs[field & (z > 1.02)] = [237, 110, 88]
    dabs[field & (z < -0.95)] = [34, 105, 121]
    dabs[field & (abs(z) < 0.22)] = paper
    accents = brush(p, dabs, a, 37, 5.4, 0.97, planes, 0.085)
    base = optical(base, accents, 0.53 * p.water + 0.21 * ground + 0.16 * p.sky)
    dots = brush(p, dabs, a + 0.36, 13, 6, 1.38, veg, 0.64)
    base = optical(base, dots, 0.77 * veg)
    # Small dragged marks inside cloth, away from seams and the face.
    if cloth.any():
        folds = brush(p, c, a, 19, 5.5, 1.8, cloth, 0.18)
        depth = np.clip((p.dist - 1.1) / 3, 0, 1) * cloth
        base = optical(base, folds, depth * 0.64)
    base = slip(p, base, 0.55)
    base = optical(base, c, 0.73 * np.exp(-p.dist / 1.34))
    # Broken coloured contours on structures, continuous deep ink on figures.
    focus = fig | cloth
    ink = np.where(
        (warm & ~focus)[..., None], np.float32([167, 46, 52]), np.float32([22, 46, 64])
    )
    strength = np.where(focus, 0.84, np.clip(0.54 + 0.24 * dry, 0.18, 0.84))
    base = optical(base, ink, strength * np.exp(-p.dist / 0.68))
    base += (p.paper * 3.3)[..., None]
    base[p.graphics] = native[p.graphics]
    return base
