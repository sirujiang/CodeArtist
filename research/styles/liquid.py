"""Layered liquid lenses. Local refraction with a shared studio light field."""

import cv2 as cv
import numpy as np
from PIL import Image

from planning import stroke_width


# OKLab conversions from CodeArtist colors/mixing.py
def to_oklab(rgb):
    c = np.asarray(rgb, dtype=float) / 255
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    lms = (
        c
        @ np.array(
            [
                [0.4122214708, 0.5363325363, 0.0514459929],
                [0.2119034982, 0.6806995451, 0.1073969566],
                [0.0883024619, 0.2817188376, 0.6299787005],
            ]
        ).T
    )
    return (
        np.cbrt(lms)
        @ np.array(
            [
                [0.2104542553, 0.793617785, -0.0040720468],
                [1.9779984951, -2.428592205, 0.4505937099],
                [0.0259040371, 0.7827717662, -0.808675766],
            ]
        ).T
    )


def from_oklab(lab):
    L, a, b = np.asarray(lab, dtype=float)
    l, m, s = (
        np.array(
            [
                L + 0.3963377774 * a + 0.2158037573 * b,
                L - 0.1055613458 * a - 0.0638541728 * b,
                L - 0.0894841775 * a - 1.291485548 * b,
            ]
        )
    ) ** 3
    c = np.array(
        [
            4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
            -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
            -0.0041960863 * l - 0.7034186147 * m + 1.707614701 * s,
        ]
    )
    c = np.clip(c, 0, 1)
    return (
        np.rint(
            255 * np.where(c <= 0.0031308, 12.92 * c, 1.055 * c ** (1 / 2.4) - 0.055)
        )
        .astype(int)
        .tolist()
    )


def pigment(source, role, settings):
    lab = to_oklab(source)
    chroma = np.linalg.norm(lab[1:])
    if role == "glint":
        return np.ones(3)
    if role == "ink":
        return np.array([0.075, 0.115, 0.20])
    if chroma < 0.035 or role == "cream":
        lab[1:] = lab[1:] * 0.6 + np.array([-0.005, -0.012])
        lab[0] = min(0.955, lab[0])
    else:
        palette = np.array(
            [to_oklab(list(bytes.fromhex(c))) for c in settings["colors"].split()]
        )
        unit = palette[:, 1:] / np.linalg.norm(palette[:, 1:], axis=1, keepdims=True)
        cost = np.linalg.norm(unit - lab[1:] / chroma, axis=1) + 0.55 * abs(
            palette[:, 0] - lab[0]
        )
        target = palette[cost.argmin()]
        if role == "patch" or (lab[0] < 0.57 and lab[1] > 0 and lab[2] > 0.03):
            target = to_oklab([149, 109, 81])
        elif (
            0.55 < lab[0] < 0.9
            and source[0] > 220
            and source[1] > 125
            and source[2] < 115
        ):
            target = to_oklab([255, 141, 40] if source[1] < 181 else [255, 204, 0])
        lab[0] += 0.24 * (target[0] - lab[0])
        lab[1:] += settings["strength"] * (target[1:] - lab[1:])
    return np.asarray(from_oklab(lab), float) / 255


def plan(doc, style):
    """Choose tint and optical class. Preserve authored material overrides."""
    cfg = style["apple"]
    for op in doc["operations"]:
        role = op["color_role"]
        color = pigment(op["source_color"], role, cfg)
        line = op["kind"] == "line"
        structure = op["purpose"] == "structure"
        # Transparent enamel needs a richer tint than its diffuse counterpart.
        if role == "base" and np.ptp(color) < 0.135 and color.mean() > 0.54:
            color = color * [0.73, 0.87, 1.04]
        elif role not in ("cream", "glint", "skin", "ink", "patch"):
            color = color + (color - color.max()) * (0.54 if role == "base" else 0.21)
        if line:
            scale = 1 if structure else style["brush"]["scale"] * 1.19
            op["pen"] = stroke_width(op, doc["size"], op["width"] * scale)
        if not op.get("material"):
            if (
                (line and not structure)
                or op["purpose"] in ("symbol", "ornament")
                or role in ("ink", "glint", "patch", "blush")
            ):
                op["material"] = "mark"
            elif (
                structure
                or op.get("outside", 0) > 6
                or role in ("accent", "gold", "leaf")
            ):
                op["material"] = "glass"
            else:
                op["material"] = "inlay"
        if (
            op["material"] == "mark"
            and role == "secondary"
            and op["purpose"] == "symbol"
        ):
            color = color * [0.52, 0.73, 0.97]
        if role == "base" and color[0] > color[2] and color[0] > 0.8:
            color = color + [0, 0.105, 0.035]
        if role == "shade":
            color = color * [0.48, 0.63, 0.91]
        color = np.clip(color, 0, 1)
        op["pigment"] = color.tolist()
        op["rgb"] = np.rint(255 * color).astype(int).tolist()


def _bell(x):
    return np.exp(-x * x)


def _sat(x):
    return np.clip(x, 0, 1)


def _mix(a, b, t):
    return a + (b - a) * t[..., None]


def _blur(a, sigma):
    if sigma <= 0.2:
        return a
    return cv.GaussianBlur(a, (0, 0), sigma, borderType=cv.BORDER_REPLICATE)


def _over(dst, color, alpha):
    # Working RGB is premultiplied. In particular transparent stock has no RGB.
    dst *= 1 - alpha[..., None]
    dst[..., :3] += color * alpha[..., None]
    dst[..., 3] += alpha


def _coverage(op, scale, n):
    # Antialias at subpixel positions before solving the surface normals.
    pts = np.array(op["points"], np.float32) * scale
    line = op["kind"] == "line"
    pen = op.get("pen", 0) * scale
    x, y, w, h = cv.boundingRect(pts)
    pad = int(np.ceil(pen * 0.5 + scale * 25 + 3))
    x0, y0 = max(0, x - pad), max(0, y - pad)
    x1, y1 = min(n, x + w + pad), min(n, y + h + pad)
    if x1 <= x0 or y1 <= y0:
        return None
    mask = np.zeros((y1 - y0, x1 - x0), np.uint8)
    offset = np.array([x0, y0], np.float32)

    def fixed(p):
        return np.rint((p - offset) * 256).astype(np.int32)

    if line:
        cv.polylines(
            mask, [fixed(pts)], False, 255, max(1, round(pen) - 1), cv.LINE_AA, 8
        )
    else:
        paths = [fixed(pts)] + [
            fixed(np.asarray(hole) * scale) for hole in op.get("holes", ())
        ]
        cv.fillPoly(mask, paths, 255, cv.LINE_AA, 8)
    return mask.astype(np.float32) / 255, x0, y0


def _profile(mask, s, radius):
    # A subpixel distance field with rounded corners and a continuous gradient.
    binary = np.uint8(mask >= 0.5)
    dist = cv.distanceTransform(binary, cv.DIST_L2, cv.DIST_MASK_PRECISE)
    outer = cv.distanceTransform(1 - binary, cv.DIST_L2, cv.DIST_MASK_PRECISE)
    sdf = (dist - outer + 0.5 - binary + mask - _blur(mask, 0.86)) / s
    d = _blur(sdf, max(1.2, 0.95 * s))
    soft = _blur(d, max(1.0, s * radius * 0.26))
    ny, nx = np.gradient(soft)
    inv = -1 / np.maximum(0.18, np.sqrt(nx * nx + ny * ny))
    return np.maximum(0, d), nx * inv, ny * inv


def _lens(dst, mask, op, offset, s, doc, cfg):
    color = np.array(op["pigment"], dtype=np.float32)
    role = op["color_role"]
    if op["material"] == "mark":
        # Legibility comes first. Large painted details catch ambient light only.
        if op["kind"] == "surface" and min(op["bounds"][2:]) > 12 and role != "glint":
            x, y, w, h = op["bounds"]
            yy, xx = np.ogrid[: mask.shape[0], : mask.shape[1]]
            u = ((xx.astype("f") + offset[0]) / s - x) / w
            v = ((yy.astype("f") + offset[1]) / s - y) / h
            lift = 0.16 * _bell((v + 0.33 * u - 0.23) / 0.28) * _bell((u - 0.32) / 0.64)
            color = _mix(color, 1, lift)
            color *= 1 - 0.24 * _sat(v)[..., None]
        elif (
            op["kind"] == "line"
            and op["purpose"] == "symbol"
            and role in ("secondary", "accent")
        ):
            # Tint all glyphs on a pane by the same scene coordinates.
            xx = (np.arange(mask.shape[1], dtype="f") + offset[0]) / s
            yy = (np.arange(mask.shape[0], dtype="f") + offset[1]) / s
            bx, by, bw, bh = doc["bounds"]
            slope = (yy[:, None] - by) / bh + 0.42 * (xx - bx) / bw
            high = _bell((slope - 0.48) / 0.14)
            low = _sat((slope - 0.58) * 2.1)
            color = _mix(color, np.float32([0.01, 0.71, 1.0]), 0.71 * high)
            color = _mix(color, np.float32([0.29, 0.05, 0.93]), 0.72 * low)
        _over(dst, color, mask)
        return
    glass = op["material"] == "glass"
    pale = role in ("glint", "cream")
    dark = role in ("shade", "ink")
    x0, y0 = offset
    x, y, w, h = op["bounds"]
    span = min(w, h) if op["kind"] == "surface" else op["pen"]
    radius = float(np.clip(span * (0.16 if glass else 0.105), 1.8, 19.0))
    if not mask.any():
        return
    d, nx, ny = _profile(mask, s, radius)
    # A faint coloured shadow falls on the previous layers, never on the lens.
    soft = min(6.8, 0.46 * radius)
    fall = cv.warpAffine(
        mask,
        np.float32([[1, 0, soft * s * 0.24], [0, 1, soft * s * 0.82]]),
        (mask.shape[1], mask.shape[0]),
    )
    shade = _blur(fall, soft * s) * (1 - mask)
    shadow = np.array([0.026, 0.075, 0.24], np.float32) + 0.26 * color
    _over(dst, shadow, _sat(shade * cfg.get("shadow", 1) * (0.245 if glass else 0.34)))
    iy, ix = np.nonzero(mask)
    d, nx, ny = d[iy, ix], nx[iy, ix], ny[iy, ix]
    px = ix.astype("f")
    py = iy.astype("f")
    # Local lens coordinates and a single, scene-wide studio environment.
    ux = (px + x0) / s
    uy = (py + y0) / s
    u, v = (ux - x) / w, (uy - y) / h
    bx, by, bw, bh = doc["bounds"]
    U, V = (ux - bx) / bw, (uy - by) / bh
    z = d / radius
    curve = np.maximum(0.0, 1 - z * 0.78) ** 1.48
    facing = -0.55 * nx - 0.835 * ny
    # Transmit a softened, displaced sample of the actual layers below.
    delta = cfg.get("refraction", 1) * s * radius * (1.05 if glass else 0.46) * curve
    blur = cfg.get("blur", 1) * s * min(3.7, radius * 0.18)
    mx, my = np.meshgrid(
        np.arange(mask.shape[1], dtype="f"), np.arange(mask.shape[0], dtype="f")
    )
    mx[iy, ix] -= nx * delta
    my[iy, ix] -= ny * delta
    old = cv.remap(
        _blur(dst, blur), mx, my, cv.INTER_LINEAR, borderMode=cv.BORDER_REPLICATE
    )[iy, ix]
    # Coloured body, with a deeper absorption band near the meniscus.
    warm = color[0] > color[2]
    tint = np.array([1, 0.71, 0.20] if warm else [0.14, 0.86, 1.0], np.float32)
    if color[1] > max(color[0], color[2]):
        tint = np.float32([0.39, 1.0, 0.78])
    if not warm and color[0] > color[1]:
        tint = np.float32([0.81, 0.54, 1.0])
    if pale:
        tint = np.float32([0.88, 0.975, 1.0])
    deep = color * (
        np.float32([0.94, 0.49, 0.38]) if warm else np.float32([0.22, 0.45, 0.93])
    )
    if pale:
        deep = np.float32([0.69, 0.82, 1.0])
    key = _bell((U - 0.25) / 0.60) * _bell((V - 0.14) / 0.57)
    depth = 0.53 * v + 0.17 * u + 0.30 * V
    pool = _bell((u - 0.65) / 0.59) * _bell((v - 0.88) / 0.255)
    dye = _mix(color, deep, _sat(0.87 * depth + 0.33 * _bell((z - 0.57) / 0.34)))
    if not warm and not dark and not pale and color[2] >= color[1]:
        # Chromatic shift of the studio fill toward the shaded flank.
        violet = _bell((U - 0.83) / 0.45) * _bell((v - 0.60) / 0.48)
        dye = _mix(dye, np.float32([0.32, 0.24, 1.0]), 0.43 * violet)
        dye = _mix(
            dye, tint, 0.36 * _bell((u - 0.17) / 0.32) * _bell((v - 0.41) / 0.53)
        )
    dye = _mix(dye, tint, pool * (0.64 if not dark else 0.25))
    dye = _mix(dye, 1, key * (0.10 if not dark else 0.05))
    if warm and not pale:
        dye = _mix(
            dye,
            np.float32([1, 0.21, 0.20]),
            0.45 * _bell((v - 0.64) / 0.38) * _bell((u - 0.87) / 0.33),
        )
    if dark and not warm:
        dye = _mix(
            dye,
            np.float32([0.47, 0.16, 0.93]),
            0.51 * _bell((v - 0.48) / 0.6) * _bell((u - 0.9) / 0.28),
        )
    k = cfg["edge"]
    # Reflected dark environment sliver, rim, and light exiting opposite the key.
    rim = np.exp(-d / max(0.75, radius * 0.085))
    dye *= (
        1
        - _sat(
            k * (0.35 * rim + 0.24 * _bell((z - 0.42) / 0.25) * (0.5 + 0.5 * facing))
        )[:, None]
    )
    # Refracted fill curves inward and converges off axis.
    focus = _bell((u - 0.76) / 0.24) + 0.52 * _bell((u - 0.13) / 0.16)
    glint = (
        _bell((z - 0.52 - 0.39 * focus) / (0.23 + 0.24 * focus))
        * _sat(-facing) ** 1.38
        * (0.37 + 0.96 * focus)
    )
    # Waterline from the studio floor. The arc bends inward on curved faces.
    bow = (v - 0.92 + 0.35 * (u - 0.42) ** 2 - 0.04 * (V - 0.5)) + 0.21 * curve * ny
    strength = np.clip((span - 34) / 95, 0.0, 1.0) * (0.46 if pale else 1.0)
    arc = _bell(bow / 0.13) * _bell((u - 0.74) / 0.29) * strength
    caustic_line = _bell((bow + 0.03) / 0.025) * _bell((u - 0.81) / 0.18) * strength
    glint += 0.43 * arc
    if pale:
        glint *= 0.44
    caustic = cfg.get("caustic", 1) * glint
    dye = _mix(dye, tint, _sat(0.73 * caustic))
    opacity = cfg["opacity"] if glass else 0.8
    absorb = _sat(
        opacity + 0.13 * depth + 0.16 * rim - 0.13 * key - 0.09 * pool - 0.12 * glint
    )
    if pale:
        absorb = _sat(0.83 + 0.12 * key - 0.085 * pool)
    if dark:
        absorb = _sat(0.95 - 0.055 * key - 0.04 * pool)
    if role == "base":
        absorb += 0.31 * old[:, 3] * (1 - absorb)
        absorb = _sat(
            absorb
            - 0.09 * _bell((u - 0.4) / 0.4) * _bell((v - 0.48) / 0.38)
            + 0.10 * _bell((v - 0.67) / 0.34) * u
        )
    if role in ("accent", "gold", "leaf"):
        absorb = 0.34 + 0.66 * absorb
    # Tight reflections at grazing angles plus a broad, curved soft box.
    size = min(1.0, span / 46)
    spec_width = max(0.66, radius * 0.079)
    streak = _bell((d - radius * 0.16) / spec_width)
    direct = _sat(facing) ** 1.65
    back = _sat(-facing) ** 2
    softbox = _bell((u + 0.32 * v - 0.26) / 0.35)
    shine = streak * (
        0.09 + (0.34 + 0.98 * softbox) * direct + (0.16 + 0.8 * focus) * back
    )
    side = _bell((u - 0.19) / 0.22) * _bell((v - 0.15) / 0.21)
    shine += _bell((z - 0.47) / 0.132) * direct**3 * (0.16 + 0.97 * side)
    shine += _bell((z - 0.67) / 0.22) * direct**5 * _bell((u - 0.13) / 0.14) * 0.61
    shine += 0.36 * cfg.get("caustic", 1) * caustic_line
    shine += _bell((z - 0.57) / 0.115) * back**3 * (0.12 + 0.54 * focus)
    shine += 0.48 * _bell((z - 0.34) / 0.27) * _sat(0.83 * nx - 0.56 * ny) ** 6
    # A slightly curved soft box mirrored across the changing surface normal.
    band = (
        v
        - 0.07 * u
        + 0.64 * u * u
        - 0.39
        + 0.17 * (U - V)
        + 0.20 * curve * (ny + 0.37 * nx)
    )
    reflection = (
        _sat(0.5 - band * 20) * _bell((band + 0.09) / 0.24) * _bell((u - 0.30) / 0.5)
    )
    sheen = 0.36 * reflection + 0.16 * _bell((u - 0.24) / 0.37) * _bell(
        (v - 0.13) / 0.26
    )
    # Long, tilted reflection shared by adjacent pieces of the same pane.
    window = U + 0.54 * V - 0.55 + 0.095 * nx * curve + 0.08 * ny * curve
    sheen += 0.19 * _bell((window + 0.06) / 0.098) * _sat(0.5 - window * 120) * strength
    sheen += 0.075 * _bell((window - 0.028) / 0.009) * strength
    if op["kind"] == "line":
        sheen *= 0.46
        shine += 0.44 * _bell((z - 0.8) / 0.26) * direct
    if glass and not dark and not pale:
        # Secondary cool reflection from the opposite side.
        sheen += 0.29 * _bell((u + 0.30 * v - 1.15) / 0.082) * _bell((v - 0.69) / 0.23)
    if dark:
        sheen *= 0.55
    if not glass:
        sheen *= 0.56
    light = _sat(
        cfg["light"] * ((shine + 0.40 * caustic) * (0.47 + 0.53 * size) + sheen)
    )
    # Narrow dispersion on the inside of the polished edge only.
    spectrum = 0.25 * _bell((z - 0.30) / 0.127) * _sat(0.32 + nx * 0.6 + ny * 0.48)
    dye = _mix(dye, np.float32([1.0, 0.52, 0.84]), k * spectrum)
    if role in ("accent", "gold", "leaf") and span < 18:
        light *= 0.63
    # Specular reflection is independent of glass transmission.
    a = absorb + (1 - absorb) * old[:, 3]
    rgb = dye * absorb[:, None] + old[:, :3] * (1 - absorb[:, None])
    rgb = _mix(rgb, 1, light)
    a = a + (1 - a) * light
    hit = mask[iy, ix]
    rgba = np.column_stack([_sat(rgb), a])
    dst[iy, ix] = _mix(dst[iy, ix], rgba, hit)


def apply(doc, style, size, seed):
    n = max(640, round(size * 1.65))
    s = n / 512
    film = np.zeros((n, n, 4), np.float32)
    for op in doc["operations"]:
        region = _coverage(op, s, n)
        if region is None:
            continue
        mask, x, y = region
        tile = film[y : y + mask.shape[0], x : x + mask.shape[1]]
        _lens(tile, mask, op, (x, y), s, doc, style["apple"])
    # Filter premultiplied colour to prevent dark halos on translucent edges.
    layer = Image.fromarray(np.rint(_sat(film) * 255).astype("uint8"), "RGBa")
    return layer.resize((size, size), Image.Resampling.LANCZOS).convert("RGBA")
