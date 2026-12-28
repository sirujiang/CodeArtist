"""Granulating transparent washes, wet rims and dry loaded brush marks."""

import colorsys

import cv2 as cv
import numpy as np
from PIL import Image

from planning import stream, stroke_width


def _palette(ops):
    # The largest visible base determines the pigments for the entire subject.
    bases = [op for op in ops if op["color_role"] == "base" and op["visible"]]
    if not bases:
        return "mineral"
    rgb = max(bases, key=lambda o: o["visible"])["source_color"]
    h, s, _ = colorsys.rgb_to_hsv(*(v / 255 for v in rgb))
    if s < 0.135:
        return "berry"
    if h < 0.15 or h > 0.93:
        return "warm"
    if 0.53 < h < 0.68 and s > 0.5:
        return "mineral"
    return "herbal" if h < 0.68 else "berry"


def plan(doc, style):
    doc["paper"] = style["paper"]
    doc["palette"] = _palette(doc["operations"])
    roles = {**style["roles"], **style["sets"][doc["palette"]]}
    pigments = style["pigments"]
    painted = {}
    fields = {op["id"]: op for op in doc["operations"]}
    colors = {
        k: np.array(list(bytes.fromhex(v[1])), dtype=float) for k, v in pigments.items()
    }
    for op in doc["operations"]:
        role = op["color_role"]
        name = roles.get(role, "silver")
        line = op["kind"] == "line"
        light = role in ("cream", "glint")
        symbol = op["purpose"] == "symbol"
        under = painted.get(op["under"])
        if line:
            if op["purpose"] != "structure":
                if light:
                    name = "cream"
                elif symbol or role == "ink":
                    name = "sepia" if role != "accent" else "madder"
                elif name == under:
                    name = "sepia"
            op["pen"] = stroke_width(
                op, doc["size"], op["width"] * (1.1 if symbol else 1.0)
            )
        elif symbol and not light and name == under:
            name = "sepia"
        # Consider earlier touching surfaces as well as the dominant underpaint.
        if op["purpose"] in ("accent", "symbol") and not light and role != "blush":
            surround = {
                painted[uid]
                for uid in op["neighbors"]
                if uid in painted
                and fields[uid]["kind"] == "surface"
                and fields[uid]["purpose"] != "symbol"
                and fields[uid]["area"] > op["area"] * 3
            }
            if under:
                surround.add(under)
            if surround:

                def separation(ink, neighbors=surround):
                    return min(
                        np.linalg.norm(colors[c] - colors[ink]) for c in neighbors
                    )

                if separation(name) < 46:
                    choices = style["alternates"][op["purpose"]]
                    name = next(
                        (c for c in choices if separation(c) >= 85),
                        max(choices, key=separation),
                    )
        op["pigment"] = name
        op["rgb"] = list(bytes.fromhex(pigments[name][1]))
        op["pass"] = (
            "reserve"
            if name == "cream"
            else ("brush" if line or symbol or op.get("material") == "mark" else "wash")
        )
        op["glaze"] = bool(under and not light and not symbol and op["pass"] == "wash")
        if not op["omit"]:
            painted[op["id"]] = name


def _field(rng, h, w, pitch, sy=None):
    nh = max(2, round(h / (sy or pitch)))
    nw = max(2, round(w / pitch))
    return cv.resize(
        rng.standard_normal((nh, nw), dtype=np.float32),
        (w, h),
        interpolation=cv.INTER_CUBIC,
    )


def _paper(n, seed):
    # Independent pigment granules and a shared grain tied to paper coordinates.
    rng = stream(seed, "paper")
    scale = n / 512
    tooth = _field(rng, n, n, max(1, 0.95 * scale))
    fibre = _field(rng, n, n, 1.6 * scale, 3.8 * scale)
    dry = _field(rng, n, n, 4.2 * scale)
    return 0.8 * tooth + 0.38 * fibre + 0.21 * dry


def _stroke(mask, p, pen, rng):
    """Pressure-sensitive brush with bristles tracking the path normal."""
    ds = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    if ds[-1] < 1:
        cv.circle(mask, tuple(p[0]), max(1, round(pen * 0.5)), 1, -1)
        return
    t = np.linspace(0, ds[-1], max(4, int(ds[-1] * 1.6)))
    xy = np.column_stack([np.interp(t, ds, axis) for axis in p.T])
    tangent = np.gradient(xy, axis=0)
    normal = (
        tangent[:, ::-1]
        * [-1, 1]
        / np.maximum(np.linalg.norm(tangent, axis=1)[:, None], 0.001)
    )

    def pressure(k):
        return np.interp(t, np.linspace(0, ds[-1], k), rng.standard_normal(k))

    width = 1 + pressure(6) * 0.105 + pressure(20) * 0.028
    taper = np.minimum(t, ds[-1] - t) / min(pen * 1.4, ds[-1] * 0.3)
    width *= 0.68 + 0.32 * np.clip(taper, 0, 1)
    xy += normal * (pressure(5) * pen * 0.052)[:, None]
    r = np.maximum(0.6, pen * width * 0.5)
    for x, y, rad in np.rint(np.c_[xy, r] * 16).astype(int).tolist():
        cv.circle(mask, (x, y), rad, 1, -1, cv.LINE_8, 4)


def _dab(op, scale, n, seed):
    # Local patches keep the memory cost proportional to the brush footprint.
    pad = int(np.ceil(12 * scale))
    x, y, w, h = op["bounds"]
    x0, y0 = max(0, int(x * scale) - pad), max(0, int(y * scale) - pad)
    x1, y1 = min(n, int((x + w) * scale) + pad), min(n, int((y + h) * scale) + pad)

    def points(p):
        return np.rint(np.array(p) * scale - [x0, y0]).astype(np.int32)

    p = points(op["points"])
    mask = np.zeros((y1 - y0, x1 - x0), np.uint8)
    if op["kind"] == "line":
        _stroke(mask, p, op["pen"] * scale, stream(seed, op["id"] + "/brush"))
    else:
        cv.fillPoly(mask, [p] + [points(hole) for hole in op.get("holes", [])], 1)
    inside = cv.distanceTransform(mask, cv.DIST_L2, 5)
    outside = cv.distanceTransform(1 - mask, cv.DIST_L2, 5)
    return np.s_[y0:y1, x0:x1], (inside - outside) / scale


def _paint(canvas, paper, op, settings, ramp, seed):
    n = len(canvas)
    s = n / 512
    rect, distance = _dab(op, s, n, seed)
    dst = canvas[rect]
    tooth = paper[rect]
    h, w = distance.shape
    rng = stream(seed, op["id"])

    def noise(period, sy=None):
        return _field(rng, h, w, max(1, period * s), max(1, (sy or period) * s))

    size = op.get("pen", min(op["bounds"][2:]))
    gain = np.clip(size / 35, 0.1, 1.0).item()
    dry = op["pass"] == "brush"
    reserve = op["pass"] == "reserve"
    small = op["purpose"] in ("symbol", "ornament")
    # A ragged wetting front and a second, partly overlapping loaded edge.
    wander = noise(28) * 0.82 + noise(7) * 0.36 + noise(1.9) * 0.23
    drift = settings["wander"] * gain * (0.64 if dry else 1.0)
    d = distance + drift * wander + tooth * (0.06 + 0.21 * gain)
    blur = settings["bleed"] * (0.3 + 0.84 * gain)
    wet = np.clip(0.5 + d / (2.4 * blur), 0, 1)
    wet = wet * wet * (3 - 2 * wet)
    fringe = np.clip(0.5 + (d + gain * 1.2) / (7 * blur), 0, 1)
    cover = 0.76 * wet + 0.24 * fringe
    # A faint second pass misses the first boundary by a few paper fibres.
    if not dry and not reserve:
        offset = gain * (1.4 + 2.5 * noise(68) + 0.48 * tooth)
        halo = np.clip(0.5 + (distance + offset) / (2.8 * blur), 0, 1)
        cover = 0.83 * cover + 0.17 * halo
    if not cover.any():
        return
    # Long pressure variations and narrower tracks from individual bristle bundles.
    u = np.linspace(-1, 1, w, dtype=np.float32)[None, :]
    v = np.linspace(-1, 1, h, dtype=np.float32)[:, None]
    pressure = noise(49)
    tracks = noise(3.1, 44) if h > w else noise(44, 3.1)
    if gain > 0.5:
        # Bend fine tracks across the wash so no straight paper bands repeat.
        yy, xx = np.indices((h, w), dtype=np.float32)
        wobble = noise(62) * 3.4 * s
        tracks = cv.remap(
            tracks,
            xx + wobble,
            yy + wobble,
            cv.INTER_LINEAR,
            borderMode=cv.BORDER_REFLECT,
        )
    mottling = noise(13)
    grains = 0.79 * tooth + 0.51 * noise(0.85)
    mix = 0.57 * pressure + 0.31 * mottling + 0.11 * tracks
    tilt = rng.uniform(-0.48, 0.48)
    flow = v + tilt * u
    width = max(1.3, min(14, size * 0.09))
    rim = np.exp(-np.maximum(0, d) / width)
    edge = settings["pool"] * rim * (1.0 + 0.38 * u - 0.21 * v + 0.32 * pressure)
    load = 0.18 + 0.43 * flow + settings["bloom"] * mix - edge
    if op["pigment"] == "lilac":
        load += 0.51 * flow
    if not dry and not reserve:
        # Uneven tide marks form where water dries inside the perimeter.
        pool = (d - width * (0.69 + pressure * 0.35)) / (blur + 1.2)
        load -= 0.17 * gain * np.exp(-(pool**2)) * np.clip(0.45 + mottling, 0, 1)
        load += (
            0.20
            * gain
            * np.exp(-((u + 0.4 - tilt * v) ** 2 * 3.1 + (v - 0.22) ** 2 * 1.8))
        )
    if dry:
        load = load * 0.7 - 0.14 + 0.08 * tracks
    if reserve:
        load = 0.62 + 0.14 * mix
    load = np.clip(load, -1, 1)[:, :, None]
    dark, mid, light = ramp
    rgb = mid + np.maximum(load, 0) * (light - mid) + np.minimum(load, 0) * (mid - dark)
    # Higher pigment loading leaves stronger grain than pale reserves.
    grain = settings["grain"] * (0.24 if reserve else 0.55 if small else 1)
    strength = 0.34 + 0.72 * (1 - np.abs(mid.mean() * 2 - 1))
    rgb += grain * strength * (grains + 0.09 * tracks)[:, :, None]
    rgb = np.clip(rgb, 0.01, 1)
    # Watercolour overprint: darken at overlaps, retaining paper-coloured knockouts.
    old = dst[:, :, :3]
    alpha = dst[:, :, 3:]
    if op["glaze"]:
        factor = settings["glaze"] * (0.45 + 0.55 * rim)[:, :, None] * alpha
        rgb *= 1 - factor * (1 - old)
    opacity = 0.99 if small or reserve else 0.94
    if not reserve and not small:
        # Pigment breaks over the high points of the paper.
        opacity = (
            opacity
            - 0.12 * np.maximum(0, grains - 1.02)
            - gain * 0.042 * np.clip(pressure, 0, 2)
        )
    a = np.clip(cover * opacity, 0, 1)[:, :, None]
    carry = alpha * (1 - a)
    out = a + carry
    dst[:, :, :3] = (rgb * a + old * carry) / np.maximum(1e-6, out)
    dst[:, :, 3:] = out


def apply(doc, style, size, seed):
    n = max(512, round(1.3 * size))
    paper = _paper(n, seed)
    canvas = np.zeros((n, n, 4), np.float32)
    ramps = {
        name: np.array([list(bytes.fromhex(x)) for x in stops], np.float32) / 255
        for name, stops in style["pigments"].items()
    }
    for op in doc["operations"]:
        _paint(canvas, paper, op, style["brush"], ramps[op["pigment"]], seed)
    return Image.fromarray(np.uint8(np.clip(canvas, 0, 1) * 255 + 0.5)).resize(
        (size, size), Image.Resampling.LANCZOS
    )
