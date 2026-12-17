"""Directional broken light, atmospheric blue shade and wind-bent grass."""

from .expressive import ramp, optical, flat, blur
from .oil_marks import drag, slip, pigment_planes, recover_edges
import numpy as np
import cv2 as cv

title = "撑阳伞的女人"
version = "3.0"
accents = "284436 677637 a6a954 f2dd6a 7489ab 485279 cbc6b7 fbf1dc 89604d c57949 e4a858 d88d76 a04e47 396e78 8473a2 e8c6ac"


def paint(p):
    s, v, x, y = p.s, p.val, p.x, p.y
    w, h = p.size
    n = p.noise(9, 7)
    breeze = p.noise(22, 17)
    veg = s == 3
    ground = s == 9
    figures = np.isin(s, [5, 6, 7, 8])
    # Let vegetation inform the ground without turning paved streets into grass.
    natural = np.clip(veg.mean() * 22, 0, 1)
    rgb = optical(
        ramp(v, "1f2d32 364358 677598 a6adc2 e3ddc0 fef6ec"),
        p.rgb,
        np.full_like(v, 0.19),
    )
    clouds = 0.44 * p.noise(6, 9) + 0.3 * p.noise(14, 29) + 0.13 * p.noise(32, 53)
    sky = 0.22 + 0.45 * y + 0.055 * n + 0.5 * np.maximum(0, clouds)
    rgb[p.sky] = ramp(sky[p.sky], "375481 5985ad 8aaec8 bdcbcf f3e5cb fff6e8")
    rgb[p.water] = ramp((v + 0.085 * n)[p.water], "2e4765 477294 7498b2 b3c4c7 fbf0d7")

    daylight = 0.115 * n + 0.07 * breeze + 0.09 - 0.38 * y
    green = ramp(v + daylight, "18283c 25394a 394f3a 737e3c c3ad48 fce5a9")
    rgb[veg] = green[veg]
    rgb[ground] = (
        green * natural + ramp(v, "263945 545d77 8a95ad bbb2a1 e3d4a9") * (1 - natural)
    )[ground]
    rgb[s == 7] = ramp(v[s == 7], "152529 344a42 4e6555 848e91 c9c8c3 f4ebda")
    rgb[p.lights] = [255, 228, 164]
    rgb[p.graphics] = p.rgb[p.graphics]
    rgb = pigment_planes(p, rgb, [34, 15, -12], [-15, -13, 29], 0.68)
    if flat.get():
        return rgb
    # Upwind edge receives light; a displaced soft footprint cools the ground.
    a = p.direction.copy()
    a[p.sky] = (-0.36 + 0.18 * n + 0.08 * breeze)[p.sky]
    a[p.water] = (0.13 * n)[p.water]
    blades = veg | (ground & (natural > 0.4))
    a[blades] = (-1.12 + 0.34 * breeze + 0.21 * n)[blades]
    matte = np.float32(figures | (s == 4) | veg)

    def shift(dx, dy):
        return cv.warpAffine(
            matte,
            np.float32([[1, 0, dx * p.u], [0, 1, dy * p.u]]),
            (w, h),
            borderMode=cv.BORDER_REPLICATE,
        )

    rim = np.maximum(matte - shift(4, 6), 0)
    shadow = blur(shift(13, 18), 7 * p.u) * ground
    c = optical(rgb, np.float32([44, 56, 85]), shadow * 0.6)
    c = optical(
        c, np.float32([255, 241, 201]), rim * np.clip(0.44 + 0.19 * breeze, 0, 0.73)
    )
    wash = drag(p, c, a, 31, 7.6, 1.65, 0.28, 18, [12, 6, -11])
    b = 0.52 * c + 0.48 * wash
    fine = drag(p, b, a, 14, 3.4, 1.6, 0.31, 24, [16, 10, -14])
    b = 0.49 * b + 0.51 * fine
    # Loaded grass tips and white glints on the brightest wind-facing strokes.
    fleck = blades & (p.noise(170, 170) > 1.26)
    high = p.sky & (clouds > 0.46) | (figures & (rim > 0))
    paint = b.copy()
    paint[fleck] = [227, 193, 54]
    paint[high] = [249, 236, 213]
    d = drag(p, paint, a, 10, 3.7, 1, 0.41, 17, [11, 4, -10], fleck | high)
    b = 0.33 * b + 0.67 * d
    b = optical(
        b, rgb, np.where(p.graphics, 0.94, np.exp(-p.dist / 2) * 0.46).astype("f")
    )
    b = slip(p, b, 0.48)
    b = recover_edges(p, b, rgb, [29, 35, 66], 0.53, atmosphere=0.44)
    return b + (p.paper * 5)[..., None]
