"""Cobalt evening, gaslight, short faceted impasto and receding scalloped marks."""

import cv2 as cv
import numpy as np
from .expressive import flat, optical, ramp, blur
from .oil_marks import drag, recover_edges, slip

title = "夜间露天咖啡座"
version = "1.0"
accents = "f6cb47 ffe391 fff3bb d98623 ae5521 082556 0c396f 2365a7 628bb0 192427 486544 a88759"


def pavement(p, base, built):
    mask = p.s == 9
    if not mask.any():
        return base
    h, w = mask.shape
    out = base.clip(0, 255).astype("uint8")
    rng = p.rng
    y = 0.0
    i = count = 0
    while y < h:
        step = (10 + 23 * (y / h) ** 2) * p.u
        for x in np.arange(-step * (i % 2) * 0.5, w, step):
            X = int(x + rng.uniform(-0.12, 0.12) * step)
            Y = int(y + rng.uniform(-0.05, 0.05) * step)
            if not (0 <= X < w and 0 <= Y < h and mask[Y, X]):
                continue
            t = np.linspace(-1, 1, 7)
            span = step * rng.uniform(0.27, 0.49)
            line = np.rint(
                np.stack(
                    [
                        X + span * t,
                        Y + step * (0.13 * t * t + rng.uniform(-0.07, 0.07) * t),
                    ],
                    1,
                )
            ).astype("int32")
            col = [(16, 30, 48), (41, 66, 96), (223, 149, 45), (249, 200, 91)][
                rng.choice(4, p=[0.43, 0.23, 0.21, 0.13])
            ]
            cv.polylines(
                out, [line], False, col, max(1, round(step * 0.09)), cv.LINE_AA
            )
            count += 1
        y += step * 0.32
        i += 1
    p.passes.append(dict(curved_marks=count))
    return optical(base, out.astype("f"), mask * built * 0.68)


def paint(p):
    s, v = p.s, p.val
    n = p.noise(8, 7)
    grain = p.noise(34, 25)
    # Local lamp coverage controls both reflected blues and ochre light.
    luminous = np.float32(p.lights | ((s == 4) & (v > 0.77)))
    pool = blur(luminous, 32 * p.u)
    heat = np.clip(3.8 * pool + 0.13 * n + 0.07 * grain, 0, 1)
    warmth = np.clip((p.rgb[..., 0] - p.rgb[..., 2]) / 98, 0, 1)
    t = v + 0.055 * n + 0.03 * grain
    blue = ramp(t, "090f21 102542 245181 487da4 93aea9 e0dabc")
    gold = ramp(t, "211b15 66401c bb7320 e9ab26 fdd558 fff3af")
    balance = np.clip(warmth + 0.72 * heat, 0, 1)
    c = optical(blue, gold, balance)
    sky = 0.36 + 0.5 * p.y + 0.082 * n + 0.046 * grain
    c[p.sky] = ramp(sky[p.sky], "08112c 102358 074893 2369ad 71a9bb")
    c[s == 3] = ramp(t[s == 3], "081821 102821 285133 617033 aa9132 d2bf67")
    ground = s == 9
    c[ground] = optical(
        ramp(t, "161c28 303541 515569 84847a b1a879"),
        gold,
        np.clip(0.19 + heat + 0.23 * warmth, 0, 1),
    )[ground]
    # Estimate local land use over a wide neighbourhood; stone may also be bare rock.
    r = max(1, int(170 * p.u))
    context = cv.boxFilter(
        np.float32(s == 4) - np.float32(p.water) - 0.8 * np.float32(s == 3),
        -1,
        (2 * r + 1, 2 * r + 1),
    )
    built = np.clip(3.8 * context + 2 * (s == 4).mean() - 0.16, 0, 1)
    landscape = ramp(t + 0.055 * n, "101a25 152b3a 23414a 445a43 958335 cdaf53")
    c = optical(c, landscape, ground * (1 - built) * 0.89)
    c[p.lights] = [255, 224, 118]
    c[p.graphics] = p.rgb[p.graphics]
    if flat.get():
        return c
    a = p.direction.copy()
    a[p.sky] = (-0.92 + 0.54 * n)[p.sky]
    a[ground | p.water] = (0.15 * grain)[ground | p.water]
    a[ground] += ((1 - built) * (-0.64 + 0.33 * n))[ground]
    a[s == 4] = (1.53 + 0.14 * n)[s == 4]
    b = 0.53 * c + 0.47 * drag(p, c, a, 28, 6, 1.6, 0.2, 17, [17, 7, -13])
    b = pavement(p, b, built)
    b = 0.55 * b + 0.45 * drag(p, b, a, 13, 2.7, 1.45, 0.22, 25, [26, 11, -21])
    b = slip(p, b, 0.55)
    b = recover_edges(p, b, c, [9, 17, 33], 0.83)
    return b + (p.paper * 4)[..., None]
