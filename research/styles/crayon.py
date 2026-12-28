"""Oil sticks on white. The same tooth catches successive rubs of different colours."""

import colorsys

import cv2 as cv
import numpy as np
from PIL import Image

from planning import stream, stroke_width


def family(color):
    h, s, v = colorsys.rgb_to_hsv(*color)
    if v < 95:
        if s < 0.38:
            return "charcoal"
        return "ocean" if 0.12 < h < 0.9 else "toffee"
    if s < 0.18:
        return "chalk" if v > 229 else "pewter"
    if h < 0.044 or h > 0.95:
        return "poppy" if s > 0.56 else "berry"
    if h < 0.113:
        return "toffee" if v < 210 else "mango"
    if h < 0.2:
        return "lemon"
    if h < 0.38:
        if h > 0.31:
            return "sage"
        return "olive" if s < 0.5 else "grass"
    if h < 0.48:
        return "fern"
    if 0.55 <= h < 0.65:
        if s < 0.21:
            return "pewter"
        if s < 0.4 and h < 0.58:
            return "mint"
        return "sky" if v >= 195 else "denim"
    if h < 0.65:
        return "mint" if s < 0.45 else "pool"
    return "plum"


def value(rgb):
    return sum(a * b for a, b in zip(rgb, (0.299, 0.587, 0.114)))


def plan(doc, cfg):
    sticks = {
        key: [list(bytes.fromhex(c)) for c in ramp]
        for key, ramp in cfg["sticks"].items()
    }
    ops = doc["operations"]
    children = {}
    for o in ops:
        if not o["omit"]:
            children.setdefault(o["under"], []).append(o)
    # Read the dominant coat from visible areas, independent of the names of parts.
    animal = doc.get("category") in ("animal", "aquatic")
    bases = [o for o in ops if o["visible"] and o["color_role"] == "base"]
    coat = (
        family(
            max(bases, key=lambda o: (o["visible"], tuple(o["source_color"])))[
                "source_color"
            ]
        )
        if bases
        else None
    )
    neutral = animal and coat in (None, "chalk", "pewter", "charcoal")
    foliage = {
        tuple(o["group"])
        for o in ops
        if o["group"] and o["color_role"] == "leaf" and o["visible"]
    }
    known = {}
    warm = {"mango", "poppy", "lemon", "peach", "toffee", "bisque", "berry"}
    for op in ops:
        role, purpose = op["color_role"], op["purpose"]
        parent = known.get(op["under"])
        ground = parent["stick"] if parent else None
        level = value(parent["rgb"]) if parent else 255
        thin = op["kind"] == "line"
        symbol = purpose == "symbol"
        w, h = op["bounds"][2:]
        span = min(w, h)
        size = doc["size"]
        exterior = op.get("outside", 0) > 5
        stick = cfg["roles"].get(role) or family(op["source_color"])
        if role == "patch":
            patch = family(op["source_color"])
            if patch != "charcoal":
                stick = patch
        if animal and role == "shade":
            if neutral:
                stick = "charcoal"
            elif coat in warm:
                stick = "walnut"
        if neutral:
            if role == "cream":
                stick = "chalk"
            elif role == "ink":
                stick = "carbon"
            elif role == "blush":
                stick = "rose"
            elif role == "water" and tuple(op["group"]) in foliage:
                stick = "fern"
        if role == "leaf" and coat in ("grass", "olive", "sage"):
            stick = "lemon" if coat == "sage" else "fern"
        if animal and role == "water" and ground == "fern":
            stick = "walnut"
        if role == "water" and not animal:
            stick = (
                "sky" if op["source_color"][2] > op["source_color"][1] + 18 else "pool"
            )
        if role == "shade" and not animal:
            hue, saturation, _ = colorsys.rgb_to_hsv(*op["source_color"])
            if 0.62 < hue < 0.80:
                stick = "iris"
            elif 0.54 < hue <= 0.62:
                stick = "denim"
            elif hue < 0.1 and saturation > 0.24:
                stick = "walnut"
        if role == "secondary":
            if stick in ("mint", "pool", "sky", "denim"):
                # Small contrasting fittings break up broad areas of cool colour.
                stick = "pool" if stick == "mint" else stick
                if (
                    ground
                    in (
                        "mint",
                        "milk",
                        "pool",
                        "ocean",
                        "sky",
                        "denim",
                        "pewter",
                        "chalk",
                    )
                    and not symbol
                    and not thin
                ):
                    stick = "mango" if w > 4 * h else "lemon"
                elif exterior and not thin and span <= 61 and w > 1.25 * h:
                    stick = "lemon"
            elif stick == "plum" and ground == "pool":
                stick = "berry"
        if role == "accent" and ground in {"poppy", "berry", "toffee"}:
            stick = "pool"
        if role == "blush" and ground in warm:
            stick = "berry"
        if role == "cream" and ground in warm and not neutral:
            stick = "vanilla"
        if role == "gold" and ground in ("lemon", "mango") and not thin:
            stick = "ink" if span < 20 else "poppy"
        # A cream rubbing in the middle gives small marks space to breathe.
        marks = [
            c
            for c in children.get(op["id"], ())
            if c["purpose"] == "symbol" and c["kind"] == "surface"
        ]
        open_field = (
            len(marks) >= 2
            and span >= 90
            and stick
            not in ("ocean", "ink", "toffee", "charcoal", "denim", "iris", "walnut")
        )
        dab = (
            thin
            or symbol
            or span < 23
            or role in ("glint", "ink", "blush")
            or op.get("material") == "mark"
        )
        tone = 1
        if thin:
            weight = 1.07 if purpose != "ornament" else 0.94
            op["pen"] = round(stroke_width(op, size, op["width"] * weight), 3)
        if symbol or (thin and purpose != "structure"):
            if role in ("cream", "glint"):
                stick = "ivory" if level < 190 or purpose == "ornament" else "ink"
            elif role == "secondary":
                stick = "ink"
            elif role == "ink" and level < 140 and parent and not neutral:
                stick = "night"
            elif role in ("leaf", "accent", "water", "gold"):
                tone = 2 if level > 155 and (symbol or role != "gold") else 1
            if symbol and abs(level - value(sticks[stick][tone])) < 57:
                stick, tone = ("ivory" if level < 138 else "ink"), 1
        if role == "glint" and not symbol:
            stick = "ivory"
        if role == "ink" and not symbol and ground in ("ocean", "ink"):
            stick = "night"
        if op.get("material") == "glass" and role == "water":
            stick = "mist"
        light = 0.12
        if open_field:
            light = 0.83 if stick == "mint" else 0.37
        elif stick == "mint" and span < 200:
            light = 0.03
        if stick == "charcoal":
            light = 0.025
        if dab:
            light = 0
        # The four swatches are a wax ground, side pigment, return stroke and tip.
        base, _, edge, tip = sticks[stick]
        pigment = sticks[stick][tone]
        if (
            role == "base"
            and not dab
            and stick in ("mint", "mango", "grass", "lemon", "pool", "poppy")
        ):
            if op["visible"] < 0.53 * op["area"] or any(
                c["color_role"] == "cream" and c["area"] > 0.2 * op["area"]
                for c in children.get(op["id"], ())
            ):
                pigment = [round(a + 0.27 * (b - a)) for a, b in zip(pigment, edge)]
                light = 0.0
            if open_field:
                light = 0.83 if stick == "mint" else 0.48
            elif stick == "mint" and any(
                c.get("material") == "glass" and c["area"] > 0.15 * op["area"]
                for c in children.get(op["id"], ())
            ):
                light = 0.5
        rgb = [round(a + (b - a) * light) for a, b in zip(pigment, base)]
        rim = 0 if dab else min(cfg["brush"]["rim"], 2.0 + 0.048 * span)
        if not exterior:
            rim *= 0.66
        if stick == "ivory":
            rim = 0
        op.update(
            stick=stick,
            rgb=rgb,
            light=light,
            rim=round(rim, 2),
            wax=[base, pigment, edge, tip],
            dab=dab,
        )
        known[op["id"]] = op


def field(rng, shape, scale):
    h, w = shape
    grid = rng.standard_normal(
        (max(2, round(h / scale)), max(2, round(w / scale))), dtype=np.float32
    )
    if grid.shape == shape:
        return grid
    return cv.resize(grid, (w, h), interpolation=cv.INTER_CUBIC)


def sat(x):
    return x.clip(0.0, 1.0)


def mix(a, b, t):
    return a + (b - a) * t[..., None]


def path(points, closed, amplitude, rng):
    """Sample at equal distances so straight and curved segments take equal drift."""
    p = np.asarray(points, np.float32)
    if closed:
        p = np.vstack((p, p[0]))
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    if d[-1] < 2:
        return p
    u = np.union1d(
        d[:-1], np.linspace(0, d[-1], max(4, int(d[-1] / 1.7)), endpoint=not closed)
    )
    xy = np.column_stack([np.interp(u, d, v) for v in p.T])
    # Include authored corners even on very sparsely sampled outlines.
    for wavelength, amount in ((33.0, 0.86), (10.0, 0.26), (3.7, 0.11)):
        n = max(3, round(d[-1] / wavelength))
        jitter = rng.standard_normal((n, 2))
        if closed:
            jitter = np.vstack((jitter, jitter[0]))
        knots = np.linspace(0, d[-1], len(jitter))
        xy += (
            amplitude
            * amount
            * np.column_stack([np.interp(u, knots, v) for v in jitter.T])
        )
    return xy.astype(np.float32)


def tracing(rings, shape, rng, scale, width):
    """Interrupted pulls of the corner of the stick, easing away from its track."""
    tracks = np.zeros(shape, np.uint8)
    for pts in rings:
        p = np.vstack([pts, pts[0]])
        ds = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
        length = ds[-1]
        if length < 60 * scale:
            continue
        sign = 1 if cv.contourArea(pts, oriented=True) > 0 else -1

        def follow(u, length=length, ds=ds, p=p):
            return np.column_stack([np.interp(u % length, ds, q) for q in p.T])

        for _ in range(max(1, round(length / (scale * 118)))):
            offset = rng.uniform(0.0, length)
            u = np.linspace(
                0.0, min(length * 0.28, rng.uniform(46.0, 151.0) * scale), 64
            )
            q = follow(offset + u)
            tang = follow(offset + u + 6 * scale) - follow(offset + u - 6 * scale)
            normal = (
                sign
                * np.column_stack([-tang[:, 1], tang[:, 0]])
                / np.maximum(1.0, np.linalg.norm(tang, axis=1, keepdims=True))
            )
            t = u / u[-1]
            sway = (
                rng.uniform(-0.52, 1.18)
                + rng.uniform(0.21, 1.0) * np.sin(3.14 * t)
                + rng.uniform(-1.0, 1.0) * (t - 0.5)
            )
            q += normal * (sway * width * scale)[:, None]
            wt = rng.uniform(0.15, 0.58) * width * scale
            for i in range(0, 63, 9):
                thickness = max(1, round(wt * (0.32 + np.sin(3.14 * (i + 4) / 63))))
                cv.polylines(
                    tracks,
                    [np.rint(q[i : i + 10]).astype(np.int32)],
                    False,
                    255,
                    thickness,
                    cv.LINE_AA,
                )
    return tracks.astype(np.float32) / 255


def distance(op, rng, scale, origin, shape, wobble):
    mask = np.zeros(shape, np.uint8)
    closed = op["kind"] == "surface"
    routes = [op["points"], *op.get("holes", ())]
    rings = [
        np.rint((path(p, closed, wobble, rng) - origin) * scale).astype(np.int32)
        for p in routes
    ]
    if closed:
        cv.fillPoly(mask, rings, 1)
        inner = cv.distanceTransform(mask, cv.DIST_L2, 5)
        outer = cv.distanceTransform(1 - mask, cv.DIST_L2, 5)
        return (inner - outer + 0.5 - mask) / scale, rings
    cv.polylines(mask, rings, False, 1, 1)
    return op["pen"] * 0.5 - cv.distanceTransform(
        1 - mask, cv.DIST_L2, 5
    ) / scale, rings


def tooth(shape, scale, seed, strength):
    rng = stream(seed, "crayon/substrate")
    return strength * (
        0.64 * field(rng, shape, 1)
        + 0.63 * field(rng, shape, max(1.35, scale * 0.89))
        + 0.49 * field(rng, shape, scale * 2.1)
        + 0.28 * field(rng, shape, scale * 3.55)
    )


def paint(op, scale, grain, seed, brush, detail):
    x, y, w, h = op["bounds"]
    span = min(w, h)
    pad = 19
    x0, y0 = max(0, int((x - pad) * scale)), max(0, int((y - pad) * scale))
    x1, y1 = int((x + w + pad) * scale), int((y + h + pad) * scale)
    paper = grain[y0:y1, x0:x1]
    shape = paper.shape
    line = op["kind"] == "line"
    width = op["pen"] if line else span
    strength = min(1.0, width / 35 + 0.08)
    id_ = str(op["id"])
    rng = stream(seed, id_ + "/drag")

    def f(period):
        return field(rng, shape, max(1, scale * period))

    wobble = brush["wobble"] * min(1.95, 0.28 + width * 0.031)
    origin = np.array([x0, y0], np.float32) / scale
    d, rings = distance(
        op, stream(seed, id_ + "/outline"), scale, origin, shape, wobble
    )
    salt = (0.83 * paper + 0.36 * f(0.75)) * detail
    drift = f(29)
    mid = f(9)
    d += strength * (0.31 * mid + 0.29 * f(3.3)) + 0.39 * salt
    base, stick, edge, tip = np.asarray(op["wax"], np.float32)
    if op["dab"]:
        small = min(1, width / 12)
        if line:
            d += min(1.3, width * 0.082) * (drift + mid * 0.45)
        alpha = sat(0.61 + d / (0.42 + small * 1.66) + salt * 0.28)
        press = 1.32 if op["purpose"] == "symbol" else 1.11
        if (
            line
            and op["purpose"] in ("line", "ornament")
            and op["color_role"] in ("leaf", "accent", "blush", "gold", "water")
        ):
            alpha *= sat(0.91 + 0.19 * mid + 0.41 * salt)
            press = 0.94
        rub = sat(press + 0.185 * drift + 0.107 * mid + 0.5 * salt)
        if not line and op["color_role"] == "blush" and span > 27:
            v = np.arange(shape[0], dtype=np.float32)[:, None] / scale
            ax = np.arange(shape[1], dtype=np.float32)[None, :] / scale
            track = (ax + v * rng.uniform(0.75, 1.4)) * 0.54 + 1.21 * mid + 0.95 * drift
            rub = sat(
                rub
                * (
                    1.33
                    - 1.12 * (v + origin[1] - y) / h
                    + 0.11 * drift
                    + 0.085 * np.sin(track)
                )
                + 0.16 * salt
            )
        if op["color_role"] == "ink" and op["purpose"] == "symbol":
            rub = 0.32 + 0.68 * rub
        color = mix(base, stick, 0.06 + 0.94 * rub)
        color = mix(color, edge, 0.31 * rub * sat(0.41 + 0.31 * mid + 0.36 * salt))
        return y0, x0, color, alpha
    # Roll the wide side across the form, lifting between arcs.
    angle = rng.uniform(-1.18, -0.45)
    yy, xx = np.ogrid[: shape[0], : shape[1]]
    u = (xx.astype(np.float32) - shape[1] / 2) / scale
    v = (yy.astype(np.float32) - shape[0] / 2) / scale
    along = u * np.cos(angle) + v * np.sin(angle)
    across = v * np.cos(angle) - u * np.sin(angle)
    sweep = (across + 0.00094 * along**2 + 2.7 * drift + mid * 0.87) * rng.uniform(
        0.28, 0.46
    )
    drag = brush["drag"] * (
        0.12 * np.sin(sweep)
        + 0.068 * np.sin(2.17 * sweep + 0.5 * mid)
        + 0.055 * np.sin(5.2 * sweep + mid)
    )
    rim = op["rim"]
    spread = min(31.0, span * 0.18)
    roll = sat(1.0 - d / spread + 0.14 * drift + 0.10 * mid)
    force = 1.03 + 0.18 * drift + 0.12 * mid + drag * 1.3 + 0.57 * salt
    body = sat(force) * (1.0 - op["light"])
    color = mix(base, stick, body)
    # Coloured crumbs get caught on the tooth just inside the outline.
    back = sat(
        0.22
        + 0.24 * drift
        + 0.09 * mid
        + 0.26 * np.sin(d * 0.62 + drift * 1.33)
        + 0.55 * salt
    )
    color = mix(color, edge, sat(roll * back * 1.43))
    color += ((0.6 * paper + salt + 0.32 * mid) * 6)[..., None]
    # A side pass leaves flecks of the undercoat, most visible in half-tones.
    fleck = sat(0.46 * salt + 0.13 * mid + 0.1 * drift + drag - 0.22)
    color = mix(color, edge, fleck * 0.43 * (1.0 - op["light"]))
    # A slack, broken second stroke laid alongside the firm first contour.
    track = rim * (1.17 + 0.44 * drift + 0.10 * mid)
    pressure = 0.97 + 0.26 * drift + 0.14 * mid
    echo = sat(1.1 - abs(d - track) / (0.56 * rim + 0.4) + salt * 0.72)
    echo *= sat(0.35 + 0.46 * drift + 0.21 * mid) * brush["retrace"]
    color = mix(color, edge, echo)
    weight = rim * (0.45 + 0.152 * drift + 0.043 * mid)
    bite = sat(0.59 + (weight - abs(d)) / (0.5 + rim * 0.23) + salt * 0.34)
    bite *= sat(1.29 + 0.13 * mid + 0.26 * drift + 0.42 * salt)
    if rim > 0:
        tracks = tracing(rings, shape, stream(seed, id_ + "/trace"), scale, rim)
        bite = np.maximum(
            bite,
            tracks
            * sat(0.71 + 0.33 * salt + 0.19 * mid)
            * brush["retrace"]
            * (1.0 - op["light"] * 0.49),
        )
    color = mix(color, mix(edge, tip, sat(pressure + 0.37 * salt)), bite)
    alpha = np.maximum(sat(0.61 + d / (1.9 * strength + 0.3) + salt * 0.4), bite)
    return y0, x0, color, alpha


def apply(doc, cfg, size, seed):
    side = max(512, min(1152, size * 2), size)
    scale = side / 512.0
    brush = cfg["brush"]
    grain = tooth((side, side), scale, seed, brush["tooth"])
    canvas = np.zeros((side, side, 4), np.float32)
    for op in doc["operations"]:
        y, x, rgb, a = paint(op, scale, grain, seed, brush, min(1.0, 0.55 + size / 620))
        h, w = a.shape
        dst = canvas[y : y + h, x : x + w]
        dst *= 1.0 - a[..., None]
        dst[..., :3] += rgb * a[..., None]
        dst[..., 3] += a * 255
    if size > 240:
        # A little wax is pushed into neighbouring grooves by the last rub.
        canvas = cv.GaussianBlur(canvas, (5, 5), 0.34 * scale)
    if side != size:
        canvas = cv.resize(canvas, (size, size), interpolation=cv.INTER_AREA)
    canvas[..., :3] *= 255.0 / np.maximum(1.0, canvas[..., 3:])
    return Image.fromarray(np.rint(canvas.clip(0, 255)).astype(np.uint8))
