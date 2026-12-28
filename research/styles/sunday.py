"""Sunday. Draw a loose, inked cartoon from the existing vector layers."""

import cv2 as cv
import numpy as np
from PIL import Image

from planning import operation_mask, stream, stroke_width


def plan(doc, style):
    pen = style["pen"]
    ops = doc["operations"]
    children = {op["id"]: [] for op in ops}
    for op in ops:
        if op["under"] and not op["omit"]:
            children[op["under"]].append(op)
    painted = {}
    for op in ops:
        role = op["color_role"]
        purpose = op["purpose"]
        tone = style["roles"].get(role, "paper")
        below = painted.get(op["under"])
        outside = op.get("outside", 0) > 6
        _, y, w, h = op["bounds"]
        span = min(w, h)
        area = op["area"]
        fraction = op["visible"] / area
        aspect = w / h
        nested = children[op["id"]]
        symbols = any(k["purpose"] == "symbol" for k in nested)
        framing = any(k.get("material") == "glass" for k in nested)
        spot = purpose == "symbol" and op["kind"] == "surface"
        edge = 0
        finish = None
        if op["kind"] == "line":
            if purpose == "structure":
                tone = "sun"
                width = op["width"] * 0.78
                edge = pen["inner"]
                finish = "rib"
            else:
                tone = "paper" if below == "ink" else "ink"
                if role == "accent" and purpose == "symbol" and below != "ink":
                    tone = "scarlet"
                width = max(2.65, op["width"] * (0.84 if purpose == "line" else 0.71))
                if purpose == "ornament":
                    width = min(width, 2.9)
            op["pen"] = stroke_width(op, doc["size"], width)
        else:
            if role == "base":
                if framing:
                    tone = "sun" if fraction > 0.38 else "scarlet"
                elif aspect > 3 and outside:
                    tone = "scarlet"
                elif outside and any(
                    k["color_role"] == "cream"
                    and k.get("outside", 0) < 5
                    and k["area"] > 0.2 * area
                    for k in nested
                ):
                    tone = "blue" if fraction > 0.38 else "orange"
                elif symbols and any(k["color_role"] == "patch" for k in nested):
                    finish = "pied"
                elif (
                    outside
                    and aspect > 0.64
                    and any(
                        k.get("outside")
                        and k["color_role"] == "cream"
                        and k["area"] > 0.13 * area
                        for k in nested
                    )
                ):
                    tone = "orange"
                    finish = "bands"
                elif any(k["color_role"] == "blush" for k in nested):
                    tone = "orange"
            elif role == "shade" and op.get("material") == "glass":
                tone = "paper" if symbols else "sky"
                if not symbols:
                    finish = "glass"
            elif role == "secondary":
                if outside:
                    tone = "scarlet"
                    finish = "welt"
                elif below == "paper":
                    tone = "sun"
                else:
                    tone = "cream"
            elif role == "accent":
                if below == "scarlet":
                    tone = "sun"
                if aspect > 2.5 and fraction > 0.28 and span >= 20:
                    finish = "bands"
            elif role == "gold" and below == "sun":
                tone = "rose"
            elif role == "cream":
                if (
                    outside
                    and below in ("paper", "orange")
                    and aspect < 1.32
                    and area > 2300
                ):
                    tone = "ink"
                elif not outside and below in ("paper", "cream"):
                    op["omit"] = True
                elif below in ("scarlet", "blue") and aspect < 4:
                    tone = "sun"
            if role == "glint":
                op["omit"] |= purpose == "ornament"
            if spot:
                tone = "paper" if below == "ink" else "ink"
                if role in ("ink", "glint") and 0.5 < aspect < 1.14:
                    finish = "dot"
            elif not op["omit"] and tone != "ink":
                edge = pen["outer"] if outside else pen["inner"]
                if purpose == "accent" and span < 20:
                    edge = 2.6 if op["span_px"] >= 4 else 0
                if below == tone == "paper" or (
                    tone == "paper"
                    and role == "cream"
                    and below == "orange"
                    and aspect > 1.3
                ):
                    finish = "seam"
            if tone == "ink" and not spot and not symbols and area > 860:
                finish = "hatch"
        # Reserve breathing space at narrow insets and nearly buried cross-bars.
        # Compress around their own centre; leave identities and anchors unchanged.
        op["inset"] = [1.0, 1.0]
        if op["kind"] == "surface" and aspect > 3 and not nested:
            if fraction < 0.26 and outside:
                op["inset"] = [0.94, 1.0]
            elif not outside and span < 21 and purpose == "body":
                op["inset"] = [0.84, 0.71]
                edge *= 0.69
        if (
            not outside
            and aspect > 6
            and span < 40
            and purpose == "body"
            and any(k["purpose"] == "ornament" for k in nested)
        ):
            op["inset"] = [1.0, 0.80]
        if not outside and purpose == "accent" and 0.78 < aspect < 1.25 and span >= 28:
            finish = "glaze"
        if (
            outside
            and purpose == "accent"
            and 0.75 < aspect < 1.25
            and y < doc["bounds"][1] + h
        ):
            finish = "signal"
        op["edge"] = edge
        op["ink"] = tone
        op["rgb"] = list(bytes.fromhex(style["palette"][tone]))
        op["finish"] = finish
        if not op["omit"]:
            painted[op["id"]] = tone
    # A pair of small vertical marks in the same plane gets a lifted pen arc.
    for group in children.values():
        dots = [op for op in group if op["finish"] == "dot"]
        if len(dots) == 2:
            left, right = sorted(dots, key=lambda op: op["bounds"][0])
            if abs(left["bounds"][1] - right["bounds"][1]) < left["bounds"][3]:
                raised = right if left["bounds"][1] < right["bounds"][1] else left
                raised["lift"] = True
    # Interior splits follow any compression of their enclosing colour band.
    for parent in ops:
        if parent["inset"][1] < 1:
            for child in children[parent["id"]]:
                if child["kind"] == "line" and child["purpose"] == "ornament":
                    child["inset"] = parent["inset"]
    doc["ground"] = style["ground"] and doc["size"] >= 100


def _resample(points, loop):
    p = np.asarray(points, float)
    if loop:
        p = np.vstack([p, p[0]])
    ds = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    t = np.linspace(0, ds[-1], max(7, int(ds[-1] / 0.64)), endpoint=not loop)
    return np.column_stack([np.interp(t, ds, axis) for axis in p.T]), t


def _sweep(xy, pen):
    """Bend a whole drawing as one sheet so all the overlapping layers still meet."""
    x, y = (xy.T - 256) / 232
    dx = 16 * y + 4 * np.sin(3.6 * y + 1.8 * x) - 10 * x * y
    dy = -14 * x + 3 * np.sin(4.7 * x - 1.4 * y) + 8 * x * y
    strength = np.clip((x * x + y * y) * 1.7, 0, 1) * np.clip(
        (1.10 - np.maximum(abs(x), abs(y))) * 5, 0, 1
    )
    dy *= np.clip((1 - y) * 2.35, 0, 1)
    return xy + (pen["swing"] * strength[:, None]) * np.column_stack([dx, dy])


def _path(points, loop, width, rng, pen, rounding=0):
    xy, t = _resample(points, loop)
    length = t[-1]
    if rounding > 0 and length > 20:
        # Relax the turns with a circular kernel, preserving narrow negative spaces.
        sigma = min(rounding, length * 0.033) / 0.64
        pad = int(sigma * 3) + 1
        padded = np.pad(xy, ((pad, pad), (0, 0)), mode="wrap" if loop else "edge")
        xy = cv.GaussianBlur(padded, (1, 2 * pad + 1), sigma)[pad:-pad]
    xy = _sweep(xy, pen)

    def noise(period):
        n = max(3, int(length / period) + 2)
        z = rng.normal(0, 1, n)
        if loop:
            z[-1] = z[0]
        u = t / (length + 1e-6) * (n - 1)
        i = np.minimum(u.astype(int), n - 2)
        f = u - i
        return z[i] + (z[i + 1] - z[i]) * f * f * (3 - 2 * f)

    # Bow the pen along its normal. The direction of travel sets nib weight.
    tangent = np.gradient(xy, axis=0)
    if loop:
        tangent = np.roll(xy, -1, 0) - np.roll(xy, 1, 0)
    normal = np.column_stack([-tangent[:, 1], tangent[:, 0]])
    normal /= np.maximum(0.001, np.linalg.norm(normal, axis=1, keepdims=True))
    amount = pen["wander"] * min(1, 0.22 + length / 260)
    drift = 1.21 * noise(97) + 0.37 * noise(25) + 0.19 * noise(8) + 0.123 * noise(2.5)
    xy += normal * (amount * drift[:, None])
    pressure = 1 + pen["pressure"] * (
        0.64 * noise(74)
        + 0.35 * noise(14)
        + 0.18 * noise(4)
        + 0.42 * normal[:, 0] * normal[:, 1]
    )
    if not loop:
        pressure *= 1 - pen["taper"] * np.exp(
            -np.minimum(t, length - t) / max(0.1, min(9, length * 0.19))
        )
    radius = 0.5 * width * np.clip(pressure, 0.25, 1.6)
    return xy, radius


def _ink(canvas, xy, r, color, s):
    stamps = np.rint(np.c_[xy, r] * s * 16).astype(int)
    for x, y, w in stamps.tolist():
        if w > 0:
            cv.circle(canvas, (x, y), max(w, 3), color, -1, cv.LINE_8, 4)


def _stroke(canvas, points, width, color, s, rng, pen):
    xy, r = _path(points, False, width, rng, pen)
    _ink(canvas, xy, r, color, s)


def _paint_inside(canvas, xy, op, style, pigments, s, rng):
    """Clip the secondary brushwork to the current wash, before contour ink."""
    finish = op["finish"]
    if finish not in ("hatch", "bands", "pied", "welt", "glass", "glaze", "signal"):
        return
    pen = style["pen"]
    x, y, w, h = cv.boundingRect(np.float32(xy * s))
    x, y = max(x, 0), max(y, 0)
    dst = canvas[y : y + h, x : x + w]
    if not dst.size:
        return
    mask = np.zeros(dst.shape[:2], np.uint8)
    q = xy * s - (x, y)
    cv.fillPoly(mask, [np.rint(q).astype(np.int32)], 255)
    layer = dst.copy()

    def local(points):
        return np.array(points) * (w, h)

    def curve(points, width, color):
        p, t = _resample(local(points) / s, False)
        f = t / (t[-1] + 0.001)
        r = width * (0.08 + 0.55 * np.sin(np.pi * f) ** 0.62)
        p[:, 0] += 0.45 * np.sin(t * 0.26)
        _ink(layer, p, r, pigments[color], s)

    if finish in ("signal", "glaze"):
        curve([(0.18, 0.39), (0.24, 0.29), (0.33, 0.22), (0.42, 0.21)], 3.7, "cream")
    if finish == "glass":
        for a, b in [(0.19, 0.088), (0.31, 0.038), (0.85, 0.054)]:
            u = np.array(
                [[a, -0.08], [a + b, -0.08], [a + b - 0.48, 1.08], [a - 0.48, 1.08]]
            )
            cv.fillPoly(layer, [np.int32(local(u))], pigments["paper"])
            curve([(a + b + 0.025, 0), (a + b - 0.16, 0.44)], 1.9, "paper")
    if finish == "pied":
        u = np.linspace(-0.04, 1.03, 100)
        v = (
            0.18
            + 0.23 * np.exp(-(((u - 0.83) / 0.155) ** 2))
            - 0.115 * np.exp(-(((u - 0.34) / 0.18) ** 2))
            + 0.07 * np.sin(8 * u)
        )
        p = np.vstack([[-0.04, -0.1], [1.03, -0.1], np.c_[u, v][::-1]])
        cv.fillPoly(layer, [np.rint(local(p)).astype(np.int32)], pigments["orange"])
    if finish == "welt":
        cv.fillPoly(
            layer,
            [
                np.int32(
                    local(
                        [
                            (-0.1, 0.67),
                            (0.5, 0.75),
                            (1.1, 0.66),
                            (1.1, 1.1),
                            (-0.1, 1.1),
                        ]
                    )
                )
            ],
            pigments["cream"],
        )
        curve([(-0.08, 0.66), (0.53, 0.75), (1.08, 0.66)], 3.5, "ink")
        curve([(0.22, 0.38), (0.28, 0.27), (0.41, 0.24)], 3.1, "paper")
    if finish == "bands":
        if w > h:
            for a in np.arange(0.06, 0.98, 0.21):
                p = local(
                    [
                        (a, -0.05),
                        (a + 0.066, -0.05),
                        (a + 0.16, 1.05),
                        (a + 0.094, 1.05),
                    ]
                )
                cv.fillPoly(layer, [np.int32(p)], pigments["sun"])
        else:
            for a in [0.5, 0.69]:
                curve(
                    [(0.42, a - 0.14), (0.73, a), (0.9, a + 0.02), (1.05, a - 0.05)],
                    0.055 * h / s,
                    "ink",
                )
    if finish == "hatch" and pen["dry"] > 0:
        # A broad black area is worked in one direction. Broken, tapering paper
        # channels sit between runs of the nib, inside the outline.
        inset = cv.distanceTransform(mask, cv.DIST_L2, 3)
        mask[inset < 2.6 * s] = 0
        for _ in range(round(w * h / (s * s * 272) * pen["dry"])):
            a, b = rng.random(2)
            length = rng.uniform(0.11, 0.54)
            k = length * h / w * rng.uniform(0.19, 0.49)
            curve(
                [(a, b), (a - k * 0.42, b + 0.48 * length), (a - k, b + length)],
                rng.uniform(0.55, 2.55),
                "paper",
            )
    cv.copyTo(layer, mask, dst)


def _ground(canvas, ops, s, seed, pen, ink):
    mask = np.zeros((512, 512), np.uint8)
    for op in ops:
        if op["kind"] == "surface":
            mask |= operation_mask(op, 512)
    yy, xx = np.where(mask)
    if not len(xx) or yy.max() > 490:
        return
    y = yy.max()
    feet = xx[yy >= y - 6]
    left, right = feet.min(), feet.max()
    if right - left < 32:
        return
    rng = stream(seed, "ground")
    a = max(left - 52, 17)
    b = min(right + 47, 495)
    _stroke(
        canvas,
        [
            [a, y + 7],
            [a + 27, y + 2],
            [a + 17, y + 7],
            [(left + right) / 2, y + 1],
            [b - 12, y + 3],
            [b, y + 1],
        ],
        3.5,
        ink,
        s,
        rng,
        pen,
    )
    for start in [left - 4, right - 15]:
        for k in range(4):
            x = start + k * 8
            _stroke(
                canvas,
                [[x + 5, y - 2], [x - 9, y + rng.uniform(5, 10)]],
                rng.uniform(1.7, 3.6),
                ink,
                s,
                rng,
                pen,
            )


def _paper(canvas, style, seed, s):
    # Broad marker variation, then soft ink spread on absorbent white stock.
    n = len(canvas)
    rng = stream(seed, "stock")
    grain = rng.standard_normal((n, n), dtype=np.float32) * style["colour"]["grain"]

    def field(side):
        return cv.resize(
            rng.standard_normal((side, side), dtype=np.float32),
            (n, n),
            interpolation=cv.INTER_CUBIC,
        )

    noise = grain + style["colour"]["wash"] * (
        0.68 * field(21) + 0.55 * field(93) + 0.39 * field(199)
    )
    sigma = style["pen"]["softness"] * s
    rgb = canvas[:, :, :3].astype(np.float32)
    rgb += noise[:, :, None] * np.clip((255 - rgb) / 100, 0.12, 1)
    canvas[:, :, :3] = np.clip(rgb, 0, 255)
    # Blur in premultiplied colour to keep white seams white.
    if sigma > 0:
        canvas = cv.GaussianBlur(canvas, (0, 0), sigma)
        alpha = np.maximum(1, canvas[:, :, 3:].astype(np.float32))
        canvas[:, :, :3] = np.minimum(255, canvas[:, :, :3] * 255.0 / alpha)
    return Image.fromarray(canvas)


def apply(doc, style, size, seed):
    pen = style["pen"]
    pigments = {k: (*bytes.fromhex(v), 255) for k, v in style["palette"].items()}
    n = max(768, size * 2)
    s = n / 512
    canvas = np.zeros((n, n, 4), np.uint8)
    black = pigments["ink"]
    if doc["ground"]:
        _ground(canvas, doc["operations"], s, seed, pen, black)
    for op in doc["operations"]:
        rng = stream(seed, op["id"] + "/pen")
        color = pigments[op["ink"]]
        edge = op["edge"]
        p = np.asarray(op["points"])
        nib = {**pen, "swing": 0.0} if op["purpose"] == "symbol" else pen
        finish = op["finish"]
        if op["inset"] != [1.0, 1.0]:
            center = (p.min(0) + p.max(0)) * 0.5
            p = (p - center) * op["inset"] + center
        if op["kind"] == "line":
            xy, r = _path(p, False, op["pen"], rng, nib, 2.4)
            if edge:
                _ink(canvas, xy, r + edge, black, s)
            _ink(canvas, xy, r, color, s)
            if finish == "rib" and size > 96:
                for i in range(22, len(xy) - 12, 25):
                    v = xy[i + 2] - xy[i - 2]
                    v = np.array([-v[1], v[0]]) / max(0.1, np.linalg.norm(v))
                    u = np.linspace(-1, 1, 40)
                    _ink(
                        canvas,
                        xy[i] + r[i] * u[:, None] * v,
                        1.24 + 0.37 * np.cos(3 * u),
                        black,
                        s,
                    )
            continue
        if finish == "dot":
            center = p.mean(0)
            slant = -0.11 if op.get("lift") else 0.03
            p = (p - center) @ np.array([[0.51, 0], [slant, 0.69]]) + center
        strokes = [
            _path(ring, True, edge, rng, nib, pen["rounding"])
            for ring in [p, *op.get("holes", [])]
        ]
        offset = np.zeros(2)
        if edge and op["ink"] not in ("paper", "ink"):
            offset = style["colour"]["bleed"] * rng.uniform(-1, 1, 2)
        paths = [np.rint((xy + offset) * s * 16).astype(np.int32) for xy, r in strokes]
        cv.fillPoly(canvas, paths, color, cv.LINE_8, 4)
        if not op.get("holes") and (size >= 100 or finish in ("pied", "bands", "welt")):
            _paint_inside(
                canvas,
                strokes[0][0],
                op,
                style,
                pigments,
                s,
                stream(seed, op["id"] + "/fill"),
            )
        if op.get("lift") and size > 116:
            x, y, w, h = op["bounds"]
            arc = np.array(
                [
                    [-0.38, -0.59],
                    [-0.2, -0.7],
                    [-0.06, -0.72],
                    [0.15, -0.68],
                    [0.33, -0.56],
                    [0.39, -0.46],
                ]
            )
            _stroke(
                canvas,
                arc * (w, h) + (x + 0.43 * w, y + 0.47 * h),
                3.4,
                black,
                s,
                rng,
                nib,
            )
        if finish == "signal" and size > 104:
            x, y, w, h = op["bounds"]
            for angle, length in [
                (-2.93, 17),
                (-2.59, 23),
                (-2.17, 15),
                (-0.61, 15),
                (-0.23, 20),
            ]:
                unit = np.array([np.cos(angle), np.sin(angle)])
                points = (x + w * 0.5, y + h * 0.5) + np.outer(
                    [0.76 * w, 0.76 * w + length], unit
                )
                if np.all((points >= 14) & (points < 498)):
                    _stroke(canvas, points, 3.8, black, s, rng, pen)
        if edge:
            for xy, r in strokes:
                if finish == "seam":
                    lo, hi = xy[:, 1].min(), xy[:, 1].max()
                    r *= np.clip((xy[:, 1] - lo) / (hi - lo + 0.001) * 3.2 - 0.5, 0, 1)
                _ink(canvas, xy, r, black, s)
    return _paper(canvas, style, seed, s).resize((size, size), Image.Resampling.LANCZOS)
