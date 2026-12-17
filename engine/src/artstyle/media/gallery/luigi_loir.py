"""Amber atmosphere, umber silhouettes, scumbling and reflected points of light."""

import numpy as np
import cv2 as cv
from .expressive import flat, optical, ramp, blur
from .oil_marks import drag, slip

title = "Luigi Loir"
version = "2.0"
accents = "211315 331d1b 57312a 734433 976952 b07e67 c88c64 ebac6a ffc64b ffe187 edd0ae"


def reflected(p, lights, receiver):
    # A vertical trail starts at each visible luminous band, interrupted by the surface.
    w, h = p.size
    decay = np.exp(-1 / (p.u * 93))
    energy = blur(lights, 3.6 * p.u)
    for y in range(1, h):
        energy[y] = np.maximum(energy[y], energy[y - 1] * decay)
    broken = np.clip(0.28 + 0.37 * p.noise(80, 146) + 0.16 * p.noise(95, 25), 0, 1)
    return receiver * energy * broken


def paint(p):
    s, v = p.s, p.val
    n = p.noise(8, 6)
    haze = p.noise(26, 19)
    t = v + 0.032 * n + 0.021 * haze
    c = ramp(t, "281613 42251f 674334 916047 b07c5a ce9565")
    fig = (s == 5) | (s == 7)
    dark = s == 3
    c[dark] = ramp(t[dark], "1d1114 2d1716 41221a 593624 845238 986545")
    c[fig] = ramp(v[fig], "190f10 321a17 512520 a36b48 dca878 f6d299")
    ground = s == 9
    c[ground] = ramp((0.23 + 0.53 * t)[ground], "422729 6e4638 946752 a97657 bd8d69")
    c[p.water] = ramp(t[p.water], "4d2c28 725145 976d54 bc8763 e0aa7b")
    if p.sky.any():
        z = p.y / max(0.01, np.quantile(p.y[p.sky], 0.99))
        c[p.sky] = ramp(
            (z + 0.075 * n + 0.035 * haze)[p.sky],
            "eba661 f0b16b e6a768 dca16a cd9066 af7760",
        )
    # A dense bank of windows shares a dimmer pool of light than a single source.
    emit = np.float32(p.lights)

    def coverage(radius):
        size = 2 * max(1, round(radius * p.u)) + 1
        return cv.boxFilter(emit, -1, (size, size), normalize=False), size**2

    outer, total = coverage(90)
    inner, center = coverage(46)
    density = (outer - inner) / (total - center) if total > center else emit * 0
    nearby = blur(np.float32(fig), 24 * p.u)
    # Lamps concentrate into a few dabs. Distant windows merge into their walls.
    strength = np.clip(
        0.80 - 4.8 * density + 1.9 * nearby + 0.19 * haze + 0.18 * n, 0.08, 1
    )
    core = blur(emit, 1.45 * p.u) * np.clip(0.72 + 0.26 * p.noise(145, 99), 0.15, 1)
    # An emitter surrounded by sky must never turn into a dark disc.
    open_air = np.clip((blur(p.sky.astype("f"), 26 * p.u) - 0.23) * 2.5, 0, 1)
    # Estimate exposure at the perimeter, then share it across the emitter.
    count, regions = cv.connectedComponents(emit.astype("uint8"))
    exposure = np.zeros(count, dtype="f")
    np.maximum.at(exposure, regions[p.lights], open_air[p.lights])
    open_air = exposure[regions]
    strength = np.maximum(
        strength * (0.76 + 0.24 * np.clip(nearby * 8, 0, 1)), open_air
    )
    core *= strength**1.6
    c[p.lights] = [137, 83, 46]
    c = optical(c, np.float32([255, 202, 124]), open_air * emit)
    c = optical(c, np.float32([255, 186, 70]), emit * strength * 0.56)
    c[p.graphics] = p.rgb[p.graphics]
    if flat.get():
        return c
    u = p.u
    field = p.sky | p.water | ground
    a = p.direction.copy()
    a[field] = (0.1 * haze)[field]
    a[dark] = (1.37 + 0.34 * n)[dark]
    b = 0.70 * c + 0.30 * drag(p, c, a, 24, 6, 1.7, 0.45, 13, [10, 3, -4])
    b = slip(p, b, 1.03)
    # Use normalized background washes to keep foreground silhouettes out of the mist.
    front = np.float32(fig | p.graphics)
    behind = 1 - front

    def wash(color, radius):
        weight = blur(behind, radius * u)
        return blur(color * behind[..., None], radius * u) / np.maximum(
            0.001, weight[..., None]
        )

    air = np.clip(0.47 + 0.15 * n + 0.10 * haze + 0.07 * p.noise(71, 59), 0.09, 0.91)
    veil = blur(air * np.float32(~field), 7 * u)
    mid = wash(b, 2.4)
    far = wash(b, 9.5)
    mist = optical(mid, far, air)
    mist = optical(mist, np.float32([224, 157, 98]), veil * 0.57)
    # Scumbled edges and darker islands of pigment survive the veil.
    mist = optical(
        mist, b, behind * np.clip(0.25 - 0.19 * air + 0.08 * haze, 0.035, 0.29)
    )
    mist = optical(
        mist, np.float32([236, 166, 98]), 0.18 * blur(p.sky.astype("f"), 19 * u)
    )
    shadow = blur(front, 7 * u) * np.float32(ground | p.water)
    mist = optical(mist, np.float32([73, 38, 29]), 0.54 * shadow)
    # Preserve the drawing in varying degrees, with no continuous black keyline.
    actor = 0.82 * c + 0.18 * b
    actor = optical(actor, np.float32([47, 22, 17]), 0.31 * np.exp(-p.dist / 1.25))
    edge = blur(front, 1.24 * u)
    alpha = 0.28 * front + 0.72 * edge
    # Avoid undefined washes under fully occluding shapes.
    base = optical(mist, actor, front)
    soft = blur(base, 1.15 * u)
    b = optical(mist, soft, alpha)
    b = optical(b, actor, front * np.clip(0.38 + 0.15 * haze + 0.09 * n, 0.1, 0.72))
    # Hold narrow foreground silhouettes against ground of similar value.
    inside = cv.distanceTransform(fig.astype("uint8"), cv.DIST_L2, 5) / u
    thin = fig * np.exp(-inside / 2.6)
    b = optical(b, np.float32([43, 20, 13]), thin * 0.51)
    gold = np.float32([255, 174, 55])
    bloom = blur(core, 8 * u)
    b = optical(b, gold, np.clip(bloom * 1.2, 0, 0.50))
    b = optical(b, gold, 0.68 * reflected(p, core, ground | p.water))
    b = optical(b, np.float32([255, 221, 96]), np.clip(1.35 * core, 0, 0.98))
    grain = p.paper * 4.4 + p.noise(372, 121) * 2.1 + p.noise(107, 315) * 1.8
    b += (grain + 2 * haze)[..., None]
    label = np.array([False] + ["glyph_weight" in o for o in p.ops])[p.ids]
    b[label] = p.rgb[label]
    p.passes.append(dict(layered_mist=True, light_pixels=int(emit.sum())))
    return b
