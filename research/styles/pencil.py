"""Pencil on white stock. Work in 512 drawing units, with local pigment passes."""

import colorsys

import cv2 as cv
import numpy as np
from PIL import Image

from planning import stream, stroke_width


def plan(doc, cfg):
    ops = doc["operations"]
    bases = [o for o in ops if o["color_role"] == "base" and o["visible"]]
    main = "azure"
    if bases:
        h, sat, _ = colorsys.rgb_to_hsv(
            *max(bases, key=lambda o: o["visible"])["source_color"]
        )
        if sat > 0.22:
            main = (
                "tangerine"
                if h < 0.15 or h > 0.93
                else "olive"
                if h < 0.43
                else "azure"
            )
    doc["palette"] = main
    known = {}
    children = {}
    for part in ops:
        if not part["omit"]:
            children.setdefault(part["under"], []).append(part)
    for op in ops:
        role, purpose = op["color_role"], op["purpose"]
        under = known.get(op["under"])
        exterior = op.get("outside", 0) > 5
        w, h = op["bounds"][2:]
        span = min(w, h)
        aspect = w / h
        pen = cfg["roles"].get(role, "azure")
        inside = children.get(op["id"], [])
        if op["kind"] == "line":
            factor = 0.75
            if purpose == "structure":
                pen, factor = "ultra", 0.85
            elif purpose == "symbol":
                factor = 1.03
                if under in ("navy", "carbon", "ultra", "fir"):
                    pen = "reserve"
                elif role in ("glint", "cream"):
                    pen = "carbon"
            elif role == "cream":
                pen = "reserve"
            elif purpose == "ornament":
                factor = 0.6
            op["pen"] = stroke_width(op, doc["size"], op["width"] * factor)
        elif role == "base":
            pen = main
            if main == "azure" and any(
                k["color_role"] == "cream"
                and k["area"] > op["area"] * 0.2
                and not k.get("outside")
                for k in inside
            ):
                pen = "lagoon"
            elif main == "tangerine" and (
                op["visible"] < 0.32 * op["area"]
                or any(k["color_role"] == "blush" for k in inside)
            ):
                pen = "sienna"
            elif aspect > 3.1:
                pen = "lagoon"
            elif op["area"] < 6500 and main == "azure":
                pen = "vermilion"
            elif under in (main, "sienna") and not exterior:
                pen = "honey" if main == "tangerine" else "lagoon"
        elif role == "secondary":
            pen = "vermilion" if exterior else "honey" if under == "china" else "ultra"
        elif role == "accent":
            if under == "ultra" and exterior:
                pen = "honey"
            if under in ("tangerine", "sienna"):
                pen = "ultra"
        elif role == "gold" and under == "honey":
            pen = "navy"
        elif (
            role == "shade"
            and not exterior
            and aspect > 1.25
            and op["visible"] / op["area"] < 0.65
        ):
            pen = "ultra"
        elif role == "ink" and under in ("navy", "carbon"):
            pen = "reserve"
        # Find bilateral spots over a shared surface without consulting part names.
        spots = [
            k
            for k in inside
            if k["purpose"] == "symbol"
            and k["kind"] == "surface"
            and 0.48 < k["bounds"][2] / k["bounds"][3] < 1.45
        ]
        if (
            len(spots) == 2
            and not any(
                k["color_role"] == "blush" and k.get("material") == "mark"
                for k in inside
            )
            and op["kind"] == "surface"
            and doc["size"] > 100
        ):
            a, b = sorted(spots, key=lambda k: k["bounds"][0])
            ax, ay, aw, ah = a["bounds"]
            bx, by, bw, bh = b["bounds"]
            if bx - ax > 2 * aw and abs(ay - by) < ah:
                op["pinks"] = [
                    [ax, ay + ah * 0.5, -1, aw],
                    [bx + bw, by + bh * 0.5, 1, bw],
                ]
        known[op["id"]] = pen
        op["lead"] = pen
        op["rgb"] = list(bytes.fromhex(cfg["leads"][pen][1]))
        op["mark"] = bool(
            purpose in ("symbol", "ornament")
            or op.get("material") == "mark"
            or span < 15
        )
        op["angle"] = (
            4
            if aspect > 3.2
            else 84
            if aspect < 0.65
            else 119
            if main == "tangerine"
            else 105
        )
        op["border"] = bool(not op["mark"] and pen != "reserve")


def walk(p, closed, rng, wander, pitch=1.4):
    """Sample the path by arc length. Drift is shared between consecutive dabs."""
    p = np.asarray(p, float)
    if closed:
        p = np.vstack((p, p[0]))
    arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    length = arc[-1]
    t = np.linspace(0, length, max(3, int(length / pitch) + 1))
    xy = np.stack([np.interp(t, arc, z) for z in p.T], axis=1)
    for scale, amp in ((47, 1.32), (11, 0.45), (2.9, 0.18)):
        n = max(3, round(length / scale) + 1)
        drift = rng.normal(size=(n, 2))
        if closed:
            drift[-1] = drift[0]
        for j in range(2):
            xy[:, j] += (
                wander * amp * np.interp(t, np.linspace(0, length, n), drift[:, j])
            )
    return xy


def stroke(layer, xy, diameter, v, rng, s, pressure=1.0, closed=False, taper=False):
    """An uneven ribbon, with blunt contact on landing and a lighter lift."""
    vec = np.gradient(xy, axis=0)
    normal = (
        vec[:, ::-1] * (-1, 1) / np.maximum(0.01, np.linalg.norm(vec, axis=1)[:, None])
    )
    t = np.linspace(0, 1, len(xy))
    n = max(3, len(xy) // 8)
    power = rng.normal(0, 0.165, n)
    if closed:
        power[-1] = power[0]
    rad = (
        diameter
        * 0.5
        * np.clip(1 + pressure * np.interp(t, np.linspace(0, 1, n), power), 0.35, 1.6)
    )
    if not closed:
        rad *= 0.62 + 0.38 * np.minimum(1, np.minimum(t, 1 - t) * 10)
    if taper:
        rad *= np.minimum(1, np.minimum(t, 1 - t) * 5 + 0.14)
    a = normal * rad[:, None]
    poly = np.vstack((xy - a, (xy + a)[::-1]))
    cv.fillPoly(
        layer, [np.rint(poly * (s * 16)).astype("int32")], int(v), cv.LINE_AA, 4
    )


def rake(layer, rings, angle, diameter, pitch, rng, s, brush, sparse=False):
    """Cut individual pencil runs at even/odd intersections, including holes.

    A hand rotates slightly between bundles of hatching. Adjacent runs share
    a lean, but their landing, lift, pressure and stray fine marks differ.
    """
    angle = np.deg2rad(angle)
    basis = np.array([[np.cos(angle), np.sin(angle)], [-np.sin(angle), np.cos(angle)]])
    start = np.vstack(rings) @ basis.T
    end = np.vstack([np.roll(p, -1, axis=0) for p in rings]) @ basis.T
    x, y = start.T
    dx, dy = (end - start).T
    slope = dx / np.where(dy == 0, 1, dy)
    low, high = y.min(), y.max()
    u = low + rng.uniform(0.08, 0.58) * pitch
    while u < high:
        lean = rng.normal(0, 0.089)
        gain = rng.uniform(0.8, 1.1)
        for _ in range(rng.integers(4, 10)):
            hit = (y > u) != (end[:, 1] > u)
            cuts = np.sort(x[hit] + (u - y[hit]) * slope[hit])
            for left, right in zip(cuts[::2], cuts[1::2]):
                if right - left < 0.8:
                    continue
                run = left
                while run < right:
                    stop = min(right, run + rng.uniform(65, 145))
                    if right - stop < 24:
                        stop = right
                    d = diameter * rng.uniform(0.73, 1.25)
                    a = run + rng.uniform(-0.63, 0.46) * d
                    b = stop + rng.uniform(-0.52, 0.7) * d
                    run = stop
                    if b <= a or (sparse and rng.random() < 0.45):
                        continue
                    tilt = lean + rng.normal(0, 0.023)
                    v = np.linspace(a, b, max(5, round((b - a) / 2.5)))
                    t = (v - a) / (b - a)
                    offset = (v - (a + b) * 0.5) * tilt + np.sin(
                        np.pi * t
                    ) * rng.normal(0, 0.92)
                    offset += rng.normal(0, 0.18, len(t))
                    pts = np.column_stack((v, u + offset * brush["wander"])) @ basis
                    if rng.random() < 0.5:
                        pts = pts[::-1]
                    tone = 255 * min(1, gain * rng.uniform(0.76, 1.15))
                    stroke(layer, pts, d, tone, rng, s, brush["pressure"])
                    if rng.random() < 0.45:
                        scratch = pts + basis[1] * d * rng.uniform(-0.75, 0.75)
                        stroke(
                            layer,
                            scratch,
                            rng.uniform(0.55, 1.35),
                            min(255, tone * 1.2),
                            rng,
                            s,
                        )
            u += pitch * rng.uniform(0.78, 1.18)
            if u >= high:
                break


def trace(layer, points, width, rng, s, brush, strength=1, closed=True, broken=False):
    p = walk(points, closed, rng, brush["wander"] * min(0.68, width * 0.2))
    if not broken:
        stroke(layer, p, width, 255 * strength, rng, s, brush["pressure"], closed)
    else:
        a = 0
        while a < len(p) - 2:
            b = a + int(rng.integers(12, 60))
            stroke(
                layer,
                p[a:b],
                width * rng.uniform(0.6, 1.36),
                rng.uniform(125, 255) * strength,
                rng,
                s,
            )
            a = b + int(rng.integers(2, 18))


def mix(tile, color, mask, weight=1):
    alpha = (mask.astype(np.float32) * (weight / 255))[:, :, None]
    tile += (color - tile) * alpha


def line(tile, op, p, inks, s, brush, seed):
    rng = stream(seed, op["id"] + "/line")
    light, mid, dark = inks
    width = op["pen"]
    p = walk(p, False, rng, min(1, width * 0.17) * brush["wander"])
    layer = np.zeros(tile.shape[:2], np.uint8)
    mask = layer.copy()
    if width > 9:
        stroke(mask, p, width + 3.4, 255, rng, s)
        mix(tile, 255, mask)
    if op.get("outside") and op["purpose"] == "line":
        t = np.linspace(0, 1, len(p))
        p[:, 1] += rng.uniform(-2.7, 2.7) * np.sin(np.pi * t)
    stroke(layer, p, width, 255, rng, s, taper=op["purpose"] == "line")
    if op["purpose"] == "symbol":
        for pt in (p[0], p[-1]):
            cv.circle(
                layer,
                tuple(np.rint(pt * s).astype("int32")),
                int(width * s * 0.34),
                255,
                -1,
                cv.LINE_AA,
            )
    mix(tile, mid, layer)
    if op["lead"] == "reserve":
        return
    for i in range(3 if width > 8 else 1):
        layer.fill(0)
        d = (i - 1) * 0.31 if width > 8 else 0.18
        normal = np.gradient(p, axis=0)[:, ::-1] * (-1, 1)
        path = (
            p
            + normal
            / np.maximum(0.1, np.linalg.norm(normal, axis=1)[:, None])
            * width
            * d
        )
        trace(layer, path, max(1, width * 0.23), rng, s, brush, closed=False)
        mix(tile, dark if i != 0 or width < 8 else light, layer, 0.78)
    if width > 8:
        for sign in (-1, 1):
            layer.fill(0)
            path = (
                p
                + normal
                / np.maximum(0.1, np.linalg.norm(normal, axis=1)[:, None])
                * width
                * sign
                * 0.53
            )
            trace(layer, path, 1.66, rng, s, brush, closed=False, broken=True)
            mix(tile, dark, layer, 0.83)
    if op["purpose"] == "structure":
        layer.fill(0)
        for i in range(7, len(p) - 4, 13):
            v = normal[i] / max(0.1, np.linalg.norm(normal[i]))
            trace(
                layer,
                [p[i] - 0.46 * width * v, p[i] + 0.45 * width * v],
                1.9,
                rng,
                s,
                brush,
                closed=False,
            )
        mix(tile, 255, layer, 0.82)


def accents(tile, op, origin, s, brush, seed, colors, shape):
    """A few short hatches for warmth and loose paired arcs of paper light."""
    rng = stream(seed, op["id"] + "/glints")
    layer = np.zeros_like(shape)
    x, y, w, h = op["bounds"]
    if op.get("pinks"):
        deep = op["lead"] in ("navy", "ultra", "carbon", "fir")
        for cx, cy, direction, width in op["pinks"]:
            anchor = (
                np.array(
                    [
                        cx + direction * width * (0.55 if deep else 0.36),
                        cy + width * (0.74 if deep else 0.69),
                    ]
                )
                - origin
            )
            for i in range(-2, 3):
                pt = anchor + [i * width * 0.213, rng.uniform(-1.5, 1.5)]
                v = np.array([-0.085, 0.18]) * width * rng.uniform(0.8, 1.35)
                trace(
                    layer, [pt - v, pt + v], width * 0.19, rng, s, brush, closed=False
                )
        mix(
            tile,
            colors["coral" if deep else "vermilion"][1],
            cv.bitwise_and(layer, shape),
            0.94 if deep else 0.74,
        )
        layer.fill(0)
    if (
        op["mark"]
        or not op["border"]
        or op["lead"] in ("china", "navy", "ultra")
        or min(w, h) < 30
    ):
        return
    if not op.get("outside") and op["purpose"] != "accent":
        return
    if w / h > 3.5 or w / h < 0.6:
        return
    contours, _ = cv.findContours(shape, cv.RETR_EXTERNAL, cv.CHAIN_APPROX_NONE)
    if not contours:
        return
    path = max(contours, key=cv.contourArea)[:, 0, :] / s
    centre = np.array([x + w * 0.5, y + h * 0.5]) - origin
    uv = (path - centre) / [w, h]
    idx = np.argmin(uv[:, 0] + uv[:, 1] * 1.24)
    path = np.roll(path, -idx, axis=0)
    for j in range(2):
        length = int(min(w, h) * s * (0.16 if not j else 0.08))
        p = np.vstack([path[-length:], path[:length]])
        p = centre + (p - centre) * (1 - min(0.44, (5.5 + j * 4.8) / min(w, h) * 2))
        trace(layer, p, 2.9 if not j else 1.64, rng, s, brush, closed=False)
    mix(tile, 255, cv.bitwise_and(layer, shape), 0.76)


def face(tile, op, rings, inks, s, brush, seed, size, colors, origin):
    light, mid, dark = inks
    w, h = op["bounds"][2:]
    span = min(w, h)
    mark = op["mark"]
    china = op["lead"] == "china"
    fine = min(1, span / 55)
    rng = stream(seed, op["id"] + "/shape")
    rings = [walk(r, True, rng, brush["wander"] * min(1, span / 57)) for r in rings]
    shape = np.zeros(tile.shape[:2], np.uint8)
    cv.fillPoly(
        shape, [np.rint(r * s * 16).astype("int32") for r in rings], 255, cv.LINE_AA, 4
    )
    if op["border"]:
        gap = brush["gap"] * fine * (0.56 if op.get("outside") else 0.94)
        if size <= 96:
            gap *= 0.65
        radius = round(gap * s)
        reserve = cv.dilate(
            shape, cv.getStructuringElement(cv.MORPH_ELLIPSE, (2 * radius + 1,) * 2)
        )
        mix(tile, 255, reserve)
    else:
        mix(tile, 255, shape)
    if op["lead"] == "reserve":
        return
    before = tile.copy()
    rng = stream(seed, op["id"] + "/fill")
    d = brush["diameter"] * (0.45 + 0.55 * fine)
    angle = op["angle"] + rng.uniform(-15, 15)
    layer = np.zeros_like(shape)
    density = brush["spacing"] * (0.82 if size <= 96 else 1.0)
    if mark:
        mix(tile, mid, shape, 0.94)
        rake(layer, rings, angle, d * 0.68, d * 0.56, rng, s, brush)
        mix(tile, dark, layer, 0.72)
    else:
        x, y, w0, h0 = cv.boundingRect(shape)
        yy, xx = np.ogrid[: shape.shape[0], : shape.shape[1]]
        u = (xx.astype("f") - x) / max(1, w0)
        v = (yy.astype("f") - y) / max(1, h0)
        dist = cv.distanceTransform(shape, cv.DIST_L2, 5) / s
        falloff = np.clip(1 - dist / (span * 0.26), 0, 1)
        shade = np.clip((0.25 * u + 0.75 * v - 0.46) * 1.44 + falloff * 0.47, 0, 1)
        shade *= shape / 255.0
        if not china:
            # The crossing undercoat remains visible between hard strokes.
            rake(layer, rings, angle - 19, d * 1.24, d * 1.3 * density, rng, s, brush)
            mix(tile, light, layer, 0.39)
            layer.fill(0)
            rake(layer, rings, angle, d, d * density, rng, s, brush)
            mix(tile, mid, layer)
            layer.fill(0)
            rake(layer, rings, angle + 6, d * 0.66, d * 0.85 * density, rng, s, brush)
            mix(tile, mid, layer, 0.47)
            layer.fill(0)
        rake(layer, rings, angle + 21, d * 0.67, d * 0.87, rng, s, brush, sparse=True)
        mix(tile, dark, layer * shade, brush["shadow"] * (0.39 if china else 1.06))
        layer.fill(0)
        if not china:
            rake(layer, rings, angle - 7, d * 0.42, d * 1.3, rng, s, brush, sparse=True)
            mix(tile, light, layer * np.clip(1.2 - 1.6 * v, 0, 1), 0.74)
            layer.fill(0)
    # Leave a short white gutter. Preserve individual endings across the edge,
    # but rein in long stray runs at sharp corners and on very narrow strips.
    distance = cv.distanceTransform(255 - shape, cv.DIST_L2, 5) / s
    travel = 1.2 if not op.get("outside") else 2.6
    fringe = np.clip((distance - travel * fine) / (2.4 * fine + 0.32), 0, 1)
    tile += (before - tile) * fringe[:, :, None]
    if op["border"]:
        edge = stream(seed, op["id"] + "/rim")
        width = brush["rim"] * min(1, span / 32)
        for r in rings:
            trace(layer, r, width, edge, s, brush, 0.82)
        mix(tile, dark, layer, 0.76 if not china else 0.61)
        layer.fill(0)
        for r in rings:
            path = walk(r, True, edge, 1.45 * brush["wander"])
            trace(layer, path, width * 0.77, edge, s, brush, broken=True)
        mix(tile, dark, layer, 0.82)
        if size > 100:
            accents(tile, op, origin, s, brush, seed, colors, shape)


def ground(sheet, doc, colors, brush, seed, s):
    rng = stream(seed, "paper/shadow")
    layer = np.zeros(sheet.shape[:2], np.uint8)
    _, y, _, h = doc["bounds"]
    floor = y + h
    for op in doc["operations"]:
        a, b, c, d = op["bounds"]
        if b + d < floor - 9 or c < 25 or op["kind"] == "line":
            continue
        for _ in range(9):
            start = a + c * rng.uniform(-0.11, 0.45)
            stop = a + c * rng.uniform(0.6, 1.15)
            start = max(15, start)
            stop = min(497, stop)
            v = min(501, floor + rng.uniform(-4, 7))
            trace(
                layer,
                [[start, v], [stop, v + rng.uniform(-5, 3)]],
                rng.uniform(2, 5),
                rng,
                s,
                brush,
                0.74,
                False,
            )
    mix(sheet, colors["shadow"][1], layer, 0.8)


def apply(doc, cfg, size, seed):
    n = max(800, round(1.65 * size))
    s = n / 512
    sheet = np.full((n, n, 3), 255, np.float32)
    colors = {
        k: np.array([list(bytes.fromhex(c)) for c in ramp], dtype="f")
        for k, ramp in cfg["leads"].items()
    }
    brush = cfg["pencil"]
    if brush["spacing"] <= 0 or brush["diameter"] <= 0:
        raise ValueError("Pencil diameter and spacing must be positive")
    if size > 96:
        ground(sheet, doc, colors, brush, seed, s)
    for op in doc["operations"]:
        x, y, w, h = op["bounds"]
        pad = max(14, op.get("pen", 0) + 4)
        left, top = max(0, int((x - pad) * s)), max(0, int((y - pad) * s))
        tile = sheet[top : round((y + h + pad) * s), left : round((x + w + pad) * s)]
        origin = np.array([left, top]) / s
        p = np.asarray(op["points"]) - origin
        inks = colors[op["lead"]]
        if op["kind"] == "line":
            line(tile, op, p, inks, s, brush, seed)
        else:
            rings = [p] + [np.asarray(hole) - origin for hole in op.get("holes", [])]
            face(tile, op, rings, inks, s, brush, seed, size, colors, origin)
    # The tooth is fixed in paper space, shared by all pencils and independent
    # of paint order. Only places carrying pigment can pick up texture.
    rng = stream(seed, "paper/tooth")
    grain = rng.standard_normal((n, n), dtype="f")
    for pitch, amp in ((657, 0.85), (313, 0.44), (97, 0.17)):
        grain += amp * cv.resize(
            rng.standard_normal((pitch, pitch), dtype="f"),
            (n, n),
            interpolation=cv.INTER_CUBIC,
        )
    lift = np.clip(0.115 * grain + 0.29 * np.maximum(0, grain - 1.66), -0.16, 0.93)
    sheet += (
        (255 - sheet)
        * lift[:, :, None]
        * brush["grain"]
        * (0.67 if size < 100 else 1.0)
    )
    # Keep paper-coloured reserves opaque inside the sticker. Only untouched
    # paper connected to the outside can show a custom background.
    out = Image.fromarray(np.clip(sheet, 0, 255).astype("uint8"))
    untouched = np.pad(
        np.all(sheet >= 255, axis=2).astype(np.uint8), 1, constant_values=1
    )
    cv.floodFill(untouched, None, (0, 0), 2)
    out.putalpha(Image.fromarray(np.uint8(untouched[1:-1, 1:-1] != 2) * 255))
    return out.resize((size, size), Image.Resampling.LANCZOS)
