"""Single-hue cut-paper illustrations with scuffed ink and carved details."""

import colorsys

import cv2 as cv
import numpy as np
from PIL import Image

from planning import stream, stroke_width


def _value(rgb):
    return 0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2]


def _palette(style, hue):
    """Rotate ink hues together and keep the original print's light/dark order."""
    palette = {}
    for key, hexcode in style["palette"].items():
        rgb = list(bytes.fromhex(hexcode))
        h, s, v = colorsys.rgb_to_hsv(*rgb)
        h = (h + (hue - style["hue"]) / 360) % 1
        tint = np.array(colorsys.hsv_to_rgb(h, s, v))
        target = _value(rgb)
        actual = _value(tint)
        if target > actual:
            tint += (255 - tint) * ((target - actual) / max(1e-5, 255 - actual))
        elif target < actual:
            tint *= target / actual
        palette[key] = np.rint(tint).astype(int).tolist()
    return palette


def _choices(op, style, exterior, under):
    """Order acceptable plates by function before measuring value contrast."""
    role, purpose = op["color_role"], op["purpose"]
    if purpose == "structure":
        return ["umber", "copper", "peel"]
    if op["kind"] == "line" and exterior:
        return ["ink", "umber"]
    if role == "glint":
        return ["paper", "ink"]
    if op["kind"] == "line" or purpose == "symbol":
        if role == "cream":
            return ["paper", "ink"]
        if role == "accent":
            return ["peel", "ink", "paper"]
        return ["ink", "paper"]
    if role == "cream":
        return ["honey", "straw"] if exterior else ["paper", "straw", "peach"]
    if role == "accent":
        if exterior:
            return ["ink", "honey", "peel"] if op["area"] < 1600 else ["peel", "ink"]
        if op["area"] < 400:
            return ["umber", "ink", "paper"]
        return ["peel", "ink", "honey"]
    if exterior and role == "gold":
        return ["peel", "orange", "copper"]
    if exterior and role == "leaf":
        return ["ink", "peel", "orange"]
    if role == "secondary" and under:
        return ["apricot", "umber", "straw", "ink"]
    return style["roles"].get(role, style["roles"]["base"])


def plan(doc, style):
    hue = style.get("target_hue", style["hue"])
    palette = _palette(style, hue)
    doc.update(hue=hue, palette=palette)
    values = {k: _value(bytes.fromhex(v)) for k, v in style["palette"].items()}
    ops = doc["operations"]
    assigned = {}

    # Choose the dominant visible base first. Matching components share a plate.
    def priority(op):
        detail = op["purpose"] in ("ornament", "symbol", "accent", "line")
        return (detail, -op["visible"], op["id"])

    families = {}
    for op in sorted(ops, key=priority):
        role = op["color_role"]
        line = op["kind"] == "line"
        family = (op["feature"], role, op["purpose"])
        base = op["purpose"] == "body"
        under = assigned.get(op["under"])
        exterior = op.get("outside", 0) > 6
        choices = _choices(op, style, exterior, under)
        detail = op["purpose"] in ("accent", "line", "ornament", "symbol")
        threshold = 54 if detail else 32
        if role == "secondary" and not line and not exterior and under:
            threshold = 46
        neighbors = [assigned[i] for i in op["neighbors"] if i in assigned]
        if under:
            neighbors = [under] if detail else neighbors + [under]

        def score(name, adjacent=neighbors, limit=threshold):
            return min([limit] + [abs(values[name] - values[c]) for c in adjacent])

        chosen = max(choices, key=score)
        if (
            family in families
            and families[family] in choices
            and (base or score(families[family]) >= threshold)
        ):
            chosen = families[family]
        if not op["omit"] and op["visible"]:
            assigned[op["id"]] = chosen
            families.setdefault(family, chosen)
        op["plate"] = chosen
        op["rgb"] = palette[chosen]
        op["decoration"] = "none"
        op["inset"] = False
        if op["kind"] == "line":
            factor = {"structure": 0.92, "symbol": 0.65, "line": 0.57}.get(
                op["purpose"], 0.7
            )
            op["pen"] = stroke_width(op, doc["size"], max(1.8, op["width"] * factor))
        elif (
            base
            and op["span_px"] >= 22
            and op["visible"] > 2500
            and values[chosen] < 152
        ):
            op["decoration"] = "hatch" if exterior else "fleck"
        if (
            not line
            and op["span_px"] > 28
            and base
            and exterior
            and op["visible"] > 12500
            and role == "base"
        ):
            op["inset"] = True


def _field(rng, h, w, pitch):
    nh, nw = max(2, round(h / pitch)), max(2, round(w / pitch))
    return cv.resize(
        rng.standard_normal((nh, nw), dtype=np.float32),
        (w, h),
        interpolation=cv.INTER_CUBIC,
    )


def _pen(mask, points, width, rng, pressure):
    """A tapered, slightly asymmetric nib along the authored centreline."""
    length = np.r_[0, np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))]
    if length[-1] < 0.1:
        cv.circle(
            mask,
            tuple(np.rint(points[0]).astype(int)),
            max(1, round(width / 2)),
            255,
            -1,
        )
        return
    t = np.linspace(0, length[-1], max(3, round(length[-1] * 1.7)))
    xy = np.column_stack([np.interp(t, length, q) for q in points.T])
    tangent = np.gradient(xy, axis=0)
    normal = (
        tangent[:, ::-1]
        * [-1, 1]
        / np.maximum(0.01, np.linalg.norm(tangent, axis=1)[:, None])
    )

    def noise(n):
        return np.interp(t, np.linspace(0, length[-1], n), rng.standard_normal(n))

    xy += normal * (noise(5) * min(width * 0.14, 1.6))[:, None]
    taper = np.minimum(t, length[-1] - t) / max(
        0.01, min(width * 1.8, length[-1] * 0.25)
    )
    r = np.maximum(
        0.55,
        width
        * (0.5 + pressure * noise(6) * 0.48)
        * (0.49 + 0.51 * np.clip(taper, 0, 1)),
    )
    for x, y, rad in np.rint(np.c_[xy, r] * 16).astype(int).tolist():
        cv.circle(mask, (x, y), rad, 255, -1, cv.LINE_AA, 4)


def _carve(mask, op, s, rng):
    """Sparse, irregular reverse hatching, clipped away from the silhouette."""
    h, w = mask.shape
    cuts = np.zeros_like(mask)
    distance = cv.distanceTransform((mask > 128).astype(np.uint8), cv.DIST_L2, 3) / s
    pitch = 18 if op["decoration"] == "hatch" else 29
    angle = rng.uniform(-0.32, 0.32)
    for row, y in enumerate(np.arange(0, h / s, pitch * 1.35)):
        for x in np.arange(0, w / s, pitch):
            if rng.random() < 0.36:
                continue
            a = (x + row % 2 * pitch * 0.5 + rng.uniform(-3, 3)) * s
            b = (y + rng.uniform(-6, 6)) * s
            if not (0 <= a < w and 0 <= b < h and distance[int(b), int(a)] > 5):
                continue
            length = (
                rng.uniform(7, 19) if op["decoration"] == "hatch" else rng.uniform(2, 6)
            )
            dx = (angle + rng.uniform(-0.13, 0.13)) * length * s
            dy = length * s
            path = np.array(
                [
                    [a - dx / 2, b - dy / 2],
                    [a + rng.uniform(-1, 1) * s, b],
                    [a + dx / 2, b + dy / 2],
                ]
            )
            _pen(cuts, path, rng.uniform(0.95, 1.9) * s, rng, 0.2)
    return (cuts.astype(np.float32) / 255) * np.clip((distance - 3) / 3, 0, 1)


def _patch(op, n, seed, settings):
    s = n / 512
    x, y, w, h = op["bounds"]
    pad = 9
    x0, y0 = max(0, int((x - pad) * s)), max(0, int((y - pad) * s))
    x1, y1 = min(n, int((x + w + pad) * s)), min(n, int((y + h + pad) * s))
    mask = np.zeros((y1 - y0, x1 - x0), np.uint8)

    def points(p):
        return np.asarray(p) * s - [x0, y0]

    rng = stream(seed, op["id"])
    p = points(op["points"])
    if op["kind"] == "line":
        _pen(mask, p, s * op["pen"], rng, settings["pressure"])
    else:
        rings = [p] + [points(q) for q in op.get("holes", [])]
        cv.fillPoly(
            mask, [np.rint(q * 16).astype(np.int32) for q in rings], 255, cv.LINE_AA, 4
        )
        h, w = mask.shape
        yy, xx = np.indices(mask.shape, dtype=np.float32)
        gain = min(1, min(op["bounds"][2:]) / 58)

        def drift():
            return (
                settings["wander"]
                * gain
                * s
                * (
                    0.76 * _field(rng, h, w, 28 * s)
                    + 0.21 * _field(rng, h, w, 7 * s)
                    + 0.075 * _field(rng, h, w, 1.6 * s)
                )
            )

        mask = cv.remap(mask, xx + drift(), yy + drift(), cv.INTER_LINEAR)
    return np.s_[y0:y1, x0:x1], mask, rng


def apply(doc, style, size, seed):
    settings = style["print"]
    n = max(640, round(1.6 * size))
    s = n / 512
    canvas = np.zeros((n, n, 4), np.float32)
    paper = np.array(doc["palette"]["paper"], np.float32)
    for op in doc["operations"]:
        rect, mask, rng = _patch(op, n, seed, settings)
        h, w = mask.shape
        tile = canvas[rect]
        color = np.array(op["rgb"], np.float32)
        alpha = mask.astype(np.float32)[:, :, None] / 255
        old = tile[:, :, 3:] * (1 - alpha)
        value = np.clip(
            1 + 0.028 * _field(rng, h, w, 58 * s) + 0.013 * _field(rng, h, w, 12 * s),
            0.88,
            1.12,
        )
        ink = color * value[:, :, None]
        if op["decoration"] != "none":
            cuts = _carve(mask, op, s, rng) * settings["engraving"]
            mark = np.array(doc["palette"]["apricot"], np.float32)
            ink += (mark - ink) * cuts[:, :, None]
        if op["inset"]:
            distance = cv.distanceTransform(np.uint8(mask > 127), cv.DIST_L2, 5) / s
            yy, xx = np.ogrid[-1 : 1 : h * 1j, -1 : 1 : w * 1j]
            arc = np.clip((-xx * 0.68 - yy - 0.74) * 7, 0, 1)
            scratch = np.clip(
                1.5 - np.abs(distance - 5.8 - 0.78 * _field(rng, h, w, s * 22)), 0, 1
            )
            ink += (paper - ink) * (scratch * arc * 0.81)[:, :, None]
        total = alpha + old
        tile[:, :, :3] = (ink * alpha + tile[:, :, :3] * old) / np.maximum(1e-6, total)
        tile[:, :, 3:] = total
    # The paper is common to all plates. Flecks reveal paper and occasionally dark ink.
    rgb = canvas[:, :, :3]
    rng = stream(seed, "stock")
    tooth = _field(rng, n, n, max(1, s * 0.88))
    fibre = _field(rng, n, n, 2.45 * s)
    rough = _field(rng, n, n, 9 * s)
    dust = 0.87 * tooth + 0.36 * fibre + 0.14 * rough
    rgb += 255 * settings["grain"] * dust[:, :, None]
    # Rarer marks of dry stock print at a larger scale than its fibres.
    grain = _field(rng, n, n, s * 2.3)
    dust += 0.66 * np.sign(grain) * np.maximum(np.abs(grain) - 1.1, 0)
    strength = settings["wear"]
    pits = np.clip((dust - 1.60) * strength * 13, 0, 0.83)
    spots = np.clip((-dust - 1.91) * strength * 10, 0, 0.68)
    rgb += (paper - rgb) * pits[:, :, None]
    rgb += (np.array(doc["palette"]["ink"], np.float32) - rgb) * spots[:, :, None]
    canvas[:, :, 3] *= 255
    return Image.fromarray(np.uint8(np.clip(canvas, 0, 255))).resize(
        (size, size), Image.Resampling.LANCZOS
    )
