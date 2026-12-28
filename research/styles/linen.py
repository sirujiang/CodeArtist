"""Linen. Worn coloured leads on ivory paper, with directional scumbling."""

import colorsys

import cv2 as cv
import numpy as np
from PIL import Image

from planning import stream, stroke_width


def _hue(rgb, default):
    h, sat, value = colorsys.rgb_to_hsv(*(c / 255 for c in rgb))
    if sat < 0.105:
        return "ivory" if value > 0.87 else "fog" if value > 0.62 else "stone"
    if h > 0.91 or h < 0.04:
        return "peach" if sat < 0.45 else "rose"
    if h < 0.17:
        return "oat" if value > 0.78 else "wheat"
    if h < 0.45:
        return "sage"
    if h < 0.69:
        return "blue" if sat > 0.21 else "fog"
    return "violet" if h < 0.83 else default


def _light(rgb):
    return 0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2]


def _harmonize(ink, base, tones, quiet):
    # Two shared chalks shift light and shade toward the same paper temperature.
    if not quiet:
        return base
    warm = bytes.fromhex(tones["warm"])
    cool = bytes.fromhex(tones["cool"])
    ratio = 0.68 if ink in ("blue", "denim", "fog", "slate", "violet", "teal") else 0.34
    return [
        round(a + (b * ratio + c * (1 - ratio) - a) * tones["tint"])
        for a, b, c in zip(base, warm, cool)
    ]


def plan(doc, cfg):
    palette = {k: list(bytes.fromhex(v)) for k, v in cfg["palette"].items()}
    shades = {k: _light(rgb) for k, rgb in palette.items()}
    painted = {}
    doc["palette"] = []
    for op in doc["operations"]:
        role, purpose = op["color_role"], op["purpose"]
        parent = painted.get(op["under"])
        value = shades.get(parent, 255)
        ink = cfg["roles"].get(role, "stone")
        w, h = op["bounds"][2:]
        stroke = op["kind"] == "line"
        if role == "base":
            ink = _hue(op["source_color"], ink)
        elif role == "shade" and op.get("material") == "glass":
            ink = "teal"
        elif role == "cream":
            ink = "chalk" if value > 185 and parent else "ivory"
        elif role == "secondary" and parent in ("blue", "fog", "teal", "denim"):
            ink = "wheat"
        elif role == "leaf" and op["area"] < 2500:
            ink = "moss"
        elif role == "patch" and max(op["source_color"]) < 105:
            ink = "slate" if parent in ("blue", "fog") else "bark"

        if purpose == "symbol":
            if value < 148:
                ink = "chalk"
            elif abs(value - shades[ink]) < 70 or role in ("cream", "glint"):
                ink = "coffee"
            elif role == "secondary":
                ink = "teal"
        elif stroke:
            if value < 148 and role not in ("accent", "gold") and parent:
                ink = "chalk"
            elif role == "ink":
                ink = "bark"
            elif abs(value - shades[ink]) < 38:
                ink = "teal" if value >= 155 else "chalk"
        elif role == "glint" and parent and value > 220:
            ink = "denim"
        elif role == "base" and ink == parent:
            ink = {
                "oat": "wheat",
                "blue": "denim",
                "fog": "blue",
                "peach": "rose",
                "sage": "moss",
                "ivory": "shell",
            }.get(ink, "stone")

        op["soft_mark"] = (
            purpose in ("symbol", "ornament") or op.get("material") == "mark"
        )
        if stroke:
            factor = {"structure": 1, "symbol": 1.08, "ornament": 0.84}.get(purpose, 1)
            op["pen"] = stroke_width(
                op, doc["size"], op["width"] * cfg["brush"]["stroke"] * factor
            )
        op["lead"] = ink
        op["rgb"] = _harmonize(
            ink,
            palette[ink],
            cfg["tones"],
            not op["soft_mark"]
            and not stroke
            and role not in ("glint", "ink", "cream"),
        )
        op["wash"] = not stroke and not op["soft_mark"] and min(w, h) > 25
        op["rim"] = (
            0
            if stroke or op["soft_mark"]
            else (
                1
                if abs(value - shades[ink]) < 38
                or (op.get("outside") and shades[ink] > 211)
                else 0.48
            )
        )
        op["angle"] = cfg["brush"]["tilt"] + 34 * (w - h) / (w + h)
        if not op["omit"]:
            painted[op["id"]] = ink
            if ink not in doc["palette"]:
                doc["palette"].append(ink)


def _field(rng, shape, pitch):
    h, w = shape
    grid = rng.standard_normal(
        (max(2, round(h / pitch)), max(2, round(w / pitch))), dtype=np.float32
    )
    return cv.resize(grid, (w, h), interpolation=cv.INTER_CUBIC)


def _paper(seed, n, s):
    rng = stream(seed, "linen/paper")
    grain = rng.standard_normal((n, n), dtype=np.float32) * 0.64
    for pitch, weight in ((0.76, 0.58), (1.62, 0.39), (3.4, 0.2), (10, 0.10)):
        grain += _field(rng, (n, n), pitch * s) * weight
    return grain


def _rubbing(rng, u, v, length, width):
    # Unequal pitch along and across the mark produces tapered streaks.
    table = rng.standard_normal(
        (max(5, int(np.ptp(v) / width) + 5), max(5, int(np.ptp(u) / length) + 5)),
        dtype=np.float32,
    )
    return cv.remap(
        table, (u - u.min()) / length + 1, (v - v.min()) / width + 1, cv.INTER_CUBIC
    )


def _pencil_line(curve, s, rng, width):
    # Follow the path around bends. Pressure is added in the pigment pass.
    path = curve.astype(float) / 16
    dist = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    if dist[-1] < s * 2:
        return curve
    t = np.linspace(0, dist[-1], max(4, int(dist[-1] / (2.2 * s))))
    pos = np.array([np.interp(t, dist, col) for col in path.T]).T
    tangent = np.gradient(pos, axis=0)
    normal = (
        tangent[:, ::-1]
        * [1, -1]
        / np.maximum(np.linalg.norm(tangent, axis=1)[:, None], 1.0e-6)
    )
    knots = np.linspace(0, dist[-1], max(4, int(dist[-1] / (14 * s))))
    offset = np.interp(t, knots, rng.normal(size=len(knots))) + 0.28 * rng.normal(
        size=len(t)
    )
    pos += normal * (offset * s * min(0.67, width * 0.095))[:, None]
    return np.rint(pos * 16).astype(np.int32)


def _paint(tile, tooth, origin, op, s, seed, brush, detail, tints):
    shape = tooth.shape
    mask = np.zeros(shape, np.uint8)
    stroke = op["kind"] == "line"
    rings = [op["points"], *op.get("holes", [])]
    curves = [np.rint((np.array(r) * s - origin) * 16).astype(np.int32) for r in rings]
    if stroke:
        curves[0] = _pencil_line(
            curves[0], s, stream(seed, op["id"] + "/pencil"), op["pen"]
        )
        cv.polylines(
            mask, curves, False, 255, max(1, round(op["pen"] * s)), cv.LINE_AA, 4
        )
    else:
        cv.fillPoly(mask, curves, 255, cv.LINE_AA, 4)
    if not mask.any():
        return
    x, y, w, h = op["bounds"]
    span = op["pen"] if stroke else min(w, h)
    fine = min(1.0, span / 36)
    mark = op["soft_mark"]
    rng = stream(seed, op["id"] + "/rubbing")
    yy, xx = np.ogrid[: shape[0], : shape[1]]
    dx = (xx.astype("f") + origin[0]) / s - x
    dy = (yy.astype("f") + origin[1]) / s - y
    angle = np.deg2rad(op["angle"] + rng.uniform(-18, 18))
    a, b = float(np.cos(angle)), float(np.sin(angle))
    along = dx * a + dy * b
    across = dy * a - dx * b
    cloud = _field(rng, shape, 34 * s)
    across += 0.68 * cloud
    drag = _rubbing(rng, along, across, 19, 1.05)
    broad = _rubbing(rng, along, across, 40, 7)
    grain = tooth * brush["grain"]
    edge_noise = _field(stream(seed, op["id"] + "/edge"), shape, 4.5 * s)
    # Preserve the drawn silhouette; only the last fraction of the lead breaks up.
    dist = cv.distanceTransform(mask, cv.DIST_L2, 5) - cv.distanceTransform(
        255 - mask, cv.DIST_L2, 5
    )
    dist = dist / s
    form = (0.20 + 0.80 * fine) * (0.57 if mark else 1)
    grain_edge = 0.42 * grain + 0.4 * drag
    slant = _field(stream(seed, op["id"] + "/sway"), shape, 17 * s)
    drift = (
        (slant * 0.97 + edge_noise * 0.44 + grain_edge * 0.85) * form * brush["edge"]
    )
    rank = dist + drift
    feather = 0.6 + brush["feather"] * form
    coverage = np.clip(0.5 + rank / (feather * 1.48), 0, 1)
    bloom = np.clip(0.5 + (dist + drift * 0.67) / (4.1 * feather), 0, 1)
    coverage = 0.62 * coverage + 0.38 * bloom
    core = np.maximum(rank, 0)
    edge = np.exp(-core / (2 + min(15, span * 0.105)))
    pigment = np.asarray(op["rgb"], dtype=np.float32)
    light = _light(pigment)
    shade = np.asarray(
        [0.90, 1.0, 1.11] if pigment[0] > pigment[2] else [1.16, 1.0, 0.87],
        dtype=np.float32,
    )
    pressure = np.clip(0.58 * dy / h + 0.22 * dx / w - 0.36, -0.45, 0.55)
    strength = (0.58 + 0.42 * fine) * (0.63 if mark else 1.0)
    pressure = (
        (pressure * 29 + edge * 20 + cloud * 6.2 + broad * 3.0)
        * brush["pressure"]
        * strength
    )
    # Broken grain in the shadows, burnished washes in the lights.
    deposit = np.clip(
        0.48 + 0.23 * slant + 0.19 * cloud + 0.32 * edge + 0.28 * dy / h, 0.23, 1.18
    )
    if detail and span > 14 and not mark:
        # Chalk lifts over a dry, sloping cross-pass. The veil breaks in patches.
        cross = _rubbing(rng, along + 0.61 * across, across - 0.54 * along, 16, 0.61)
        scuff = _rubbing(rng, along, across, 29, 0.47)
        load = np.clip(0.46 + 0.53 * slant + 0.24 * broad + 0.42 * edge, 0.05, 1.32)
        drag = drag * load + cross * (1.02 - load * 0.72)
        dry = np.maximum(np.abs(scuff) - 1.29, 0) * np.sign(scuff)
        pressure += dry * load * 34 * brush["drag"]
        pressure -= (
            np.maximum(cross - 1.3, 0)
            * np.clip(0.85 - cloud, 0, 1.4)
            * 18
            * brush["scumble"]
        )
        pressure += np.clip(grain * 0.68 + 0.6, 0, 1.8) * load * edge * 8
    pressure += brush["drag"] * drag * (6.8 + edge * 5.0) * strength
    pressure += grain * (7 + max(0, light - 128) * 0.04) * strength * deposit
    color = pigment - pressure[:, :, None] * shade
    if op["wash"]:
        # Colour from the sky, sun and reflected peach bounces through the paper.
        # Body colour remains visible between passes. Avoid tinting white reserves.
        sun, cool, reflection, amount = tints
        height = dy / h
        pan = dx / w
        light_band = np.clip(1.25 - 1.48 * height - 0.4 * pan - 0.22 * broad, 0, 1)
        reflected = np.clip((height - 0.48) * 1.65 + 0.28 * slant - 0.18 * cloud, 0, 1)
        shadow = np.clip(pan * 0.85 + height * 0.55 - 0.45 + cloud * 0.23, 0, 1)
        color += amount * (
            (sun - pigment) * light_band[:, :, None]
            + (reflection - pigment) * reflected[:, :, None] * 0.83
            + (cool - pigment) * shadow[:, :, None] * 0.94
        )

    lift = (
        np.clip(-grain - 0.55, 0, 2.4)
        * (0.095 if detail else 0.04)
        * (0.5 if mark else 1.0)
    )
    color += (255 - color) * lift[:, :, None]
    # A light layer of ground separates unrelated overlapping pigments.
    # The top coat remains translucent; fine symbols keep their value contrast.
    if stroke or mark:
        density = 0.95 if op["purpose"] == "symbol" or op["lead"] == "chalk" else 0.81
        opacity = coverage * np.clip(
            density + 0.075 * cloud + 0.067 * grain + 0.03 * edge_noise, 0.41, 1.0
        )
    else:
        veil = brush["veil"] + (0.11 if op["lead"] in ("chalk", "ivory") else 0)
        if light < 135:
            veil += 0.13
        opacity = coverage * np.clip(
            veil
            + 0.063 * cloud
            + 0.034 * grain * deposit
            + 0.088 * edge
            + 0.017 * drag,
            0.42,
            1.0,
        )
        ground = np.array([255, 250, 241], dtype=np.float32)
        tile += (ground - tile) * (0.43 * coverage**2)[:, :, None]
    tile += (np.clip(color, 0, 255) - tile) * opacity[:, :, None]
    if op["rim"] and span > 7:
        # Discontinuous, hand-guided second contour, not a perimeter stroke.
        lag = (1.28 * cloud + 0.6 * edge_noise) * form
        nib = np.exp(-(((rank + lag - 0.5) / (0.9 + 0.46 * form)) ** 2))
        weight = np.clip(0.45 + 0.59 * slant + 0.47 * edge_noise + 0.27 * grain, 0, 1.3)
        graphite = np.maximum(pigment * 0.52 - np.array([2, 6, 10]), 0)
        line = weight * nib * (0.15 + 0.30 * op["rim"]) * brush["ghost"]
        tile += (graphite - tile) * line[:, :, None]
        if detail and span > 36 and not mark:
            # Fleeting extra guides drift across or just outside the rubbed edge.
            guide = dist + 2.3 * slant + 1.45 * cloud + 0.44 * edge_noise
            trail = np.exp(-(((guide - 2.5) / 0.77) ** 2))
            graphite_weight = np.clip(0.66 * edge_noise + 0.45 * broad - 0.26, 0, 1)
            tile += (graphite - tile) * (
                0.45 * trail * graphite_weight * brush["ghost"]
            )[:, :, None]
            # Occasionally catch a longer thread of the contour with a sharp lead.
            edge_pass = dist + 1.6 * slant + 0.26 * edge_noise
            skip = np.clip(0.98 * cloud + 0.32 * broad - 0.2, 0, 1)
            broken = np.exp(-(((edge_pass - 1.8) / 0.62) ** 2)) * skip
            tile += (graphite - tile) * (0.5 * broken * brush["ghost"])[:, :, None]


def apply(doc, cfg, size, seed):
    brush = cfg["brush"]
    n = max(640, round(size * 1.38))
    s = n / 512
    stock = bytes.fromhex(doc["background"].lstrip("#"))
    paper = np.empty((n, n, 3), dtype=np.float32)
    paper[:] = list(stock)
    tooth = _paper(seed, n, s)
    tones = cfg["tones"]
    tints = tuple(
        np.array(list(bytes.fromhex(tones[name])), dtype="f")
        for name in ("sun", "cool", "reflection")
    ) + (tones["bloom"],)
    for op in doc["operations"]:
        x, y, w, h = op["bounds"]
        pad = 14 + op.get("pen", 0)
        left, top = max(0, int((x - pad) * s)), max(0, int((y - pad) * s))
        area = np.s_[top : round((y + h + pad) * s), left : round((x + w + pad) * s)]
        _paint(
            paper[area], tooth[area], (left, top), op, s, seed, brush, size > 96, tints
        )
    if brush["smudge"] > 0 and size > 96:
        soft = cv.GaussianBlur(paper, (0, 0), 0.88 * s)
        mist = _field(stream(seed, "linen/smudge"), tooth.shape, 46 * s)
        blend = np.clip((0.44 + 0.22 * mist) * brush["smudge"], 0.12, 0.82)
        paper += (soft - paper) * blend[:, :, None]
    image = Image.fromarray(np.rint(paper).astype(np.uint8))
    return image.resize((size, size), Image.Resampling.LANCZOS).convert("RGBA")
