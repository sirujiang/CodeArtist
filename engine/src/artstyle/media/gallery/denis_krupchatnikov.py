"""Denis Krupchatnikov wet oil. All dimensions are in output pixels unless scaled explicitly."""

import math
import numpy as np
import cv2
from PIL import Image
from .planes import planes, finish
from .oil_base import Oil as Base


def oval(op):
    if op["kind"] == "ellipse":
        return op["box"]
    pts = op.get("points", [])
    if op["kind"] != "fill" or len(pts) < 12:
        return None
    pts = np.asarray(pts)
    lo, hi = pts.min(0), pts.max(0)
    radial = np.linalg.norm((2 * pts - lo - hi) / np.maximum(hi - lo, 1e-7), axis=1)
    if np.max(abs(radial - 1)) < 0.08:
        return (*lo, *hi)
    return None


class Paint:
    def __init__(self, base, rng):
        self.rgb = base
        self.rng = rng
        self.h, self.w = base.shape[:2]
        self.height = np.zeros((self.h, self.w), np.float32)
        self.wet = np.zeros_like(self.height)

    def pull(self, x, y, a, length, width, color, opacity, pickup, load):
        # Sweep a flat tuft. The same bristles travel the entire curved path.
        c, s = math.cos(a), math.sin(a)
        rx = int(abs(c) * length * 0.55 + abs(s) * width * 0.8) + 2
        ry = int(abs(s) * length * 0.55 + abs(c) * width * 0.8) + 2
        l, r = max(0, int(x) - rx), min(self.w, int(x) + rx + 1)
        t, b = max(0, int(y) - ry), min(self.h, int(y) + ry + 1)
        if l >= r or t >= b:
            return
        Y, X = np.ogrid[t:b, l:r]
        X, Y = np.float32(X - x), np.float32(Y - y)
        u = (X * c + Y * s) / length + 0.5
        bend = self.rng.uniform(-0.42, 0.42)
        v = (Y * c - X * s) / width + bend * ((u - 0.5) ** 2 - 0.08)
        hair = self.rng.normal(size=32).astype("f")[
            np.clip(((v + 0.5) * 32).astype(int), 0, 31)
        ]
        pressure = 0.46 - 0.19 * (u - 0.3) ** 2
        mask = np.clip((pressure - abs(v) + 0.025 * hair) * width, 0, 1)
        mask *= np.clip(
            np.minimum(u + 0.04 * hair, 1 - u - 0.11 * v + 0.045 * hair)
            * min(8, length),
            0,
            1,
        )
        pigment = self.rgb[t:b, l:r]
        wet = self.wet[t:b, l:r]
        # Pick up wet paint from successive contact points, then deplete the load.
        carried = np.empty((9, 3), np.float32)
        carried[0] = color
        for i in range(8):
            d = (i / 8 - 0.5) * length
            xx = min(self.w - 1, max(0, round(x + c * d)))
            yy = min(self.h - 1, max(0, round(y + s * d)))
            rate = pickup * (0.24 + 0.76 * self.wet[yy, xx]) * (0.7 + i * 0.08)
            carried[i + 1] = carried[i] + rate * (self.rgb[yy, xx] - carried[i])
        pos = np.clip(u * 8, 0, 7.999)
        k = pos.astype(int)
        tone = carried[k] + (carried[k + 1] - carried[k]) * (pos - k)[:, :, None]
        deposit = mask * np.clip((1 - 0.30 * u + 0.07 * hair) * opacity, 0, 1)
        if width > 5:
            delta = np.max(abs(self.guide[t:b, l:r] - color), axis=2)
            deposit *= 0.23 + 0.77 * np.exp(-delta / 58)
        pigment += deposit[:, :, None] * (tone + hair[:, :, None] * 2 - pigment)
        height = self.height[t:b, l:r]
        height += deposit * (load * (1 + 0.15 * hair) - 0.42 * height)
        wet += deposit * (1 - wet)


class Oil(Base):
    def paint(self, rgb, ids):
        w, h = self.size
        scale = min(w, h) / 640
        rng = np.random.default_rng(self.seed)

        def blur(a, r):
            return cv2.GaussianBlur(a, (0, 0), max(0.5, scale * r))

        def field(n):
            return cv2.resize(
                rng.normal(size=(n, n)).astype("f"),
                (w, h),
                interpolation=cv2.INTER_CUBIC,
            )

        # Break mechanically exact silhouettes before laying in the colour study.
        y, x = np.indices((h, w), dtype="f")
        ix = np.clip(
            np.rint(x + scale * (2.2 * field(15) + 0.65 * field(65))).astype(int),
            0,
            w - 1,
        )
        iy = np.clip(
            np.rint(y + scale * (1.8 * field(15) + 0.65 * field(65))).astype(int),
            0,
            h - 1,
        )
        original_ids, original_rgb = ids, rgb
        rgb, ids = rgb[iy, ix], ids[iy, ix]
        # Preserve cool glazes against warm neutrals of similar lightness.
        cool_glaze = (
            (rgb[:, :, 1] > rgb[:, :, 0])
            & (rgb[:, :, 1] > rgb[:, :, 2])
            & (rgb[:, :, 1] > 160)
        )
        rgb[cool_glaze] += np.float32([17, 24, 27])
        value = rgb.mean(2)
        chroma = rgb[:, :, 0] - rgb[:, :, 2]
        warm = np.clip((chroma - 18) / 65, 0, 1)
        boundary = (
            cv2.morphologyEx(
                ids.astype("f"), cv2.MORPH_GRADIENT, np.ones((3, 3), "uint8")
            )
            > 0
        )
        dist = (
            cv2.distanceTransform((~boundary).astype("uint8"), cv2.DIST_L2, 5) / scale
        )
        dy, dx = np.gradient(blur(np.minimum(dist, 38), 6))
        tone = (value - 166) * 0.19 - 19 + field(5) * 8 + field(18) * 3
        tone += (dx + 0.34 * dy) * scale * (17 + 15 * warm) + warm * 15
        tone += np.where(value > 210, 13, 0)
        rgb += tone[:, :, None] * np.float32([1.02, 1, 0.81])
        # Flattened shadow shapes get a cool core and a softer reflected edge.
        shadow = np.zeros(len(self.ops) + 1, "f")
        for i, op in enumerate(self.ops, 1):
            if oval(op) is not None:
                l, t, r, b = oval(op)
                if (b - t) * h < (r - l) * w * 0.53:
                    shadow[i] = 1
        cool = (
            shadow[ids]
            * np.clip((184 - value) / 36, 0, 1)
            * np.clip((value - 80) / 32, 0, 1)
        )
        # Reflected light softens the shadow, especially away from contact.
        spread = blur(cool, 9)
        rgb -= (0.46 * cool + 0.60 * spread)[:, :, None] * np.float32([60, 55, 26])
        rgb -= (shadow[ids] * warm * np.clip((value - 191) / 30, 0, 1))[
            :, :, None
        ] * np.float32([11, 35, 51])
        rgb[:, :, 2] += np.clip(145 - value, 0, 70) * 0.11
        backdrop, cast, slope = planes(
            rgb, ids, self.ops, scale, warm, value, dist, blur, field
        )
        rgb = np.clip(rgb, 9, 245)
        gy, gx = np.gradient(blur(value, 3))
        cy, cx = np.gradient(blur(chroma, 3))
        use = np.hypot(cx, cy) > np.hypot(gx, gy)
        gx, gy = np.where(use, cx, gx), np.where(use, cy, gy)
        contrast = np.hypot(gx, gy) * scale
        angle = np.where(
            contrast > 1,
            np.arctan2(gy, gx) + np.pi / 2,
            np.where(warm > 0.5, 1.48 + field(6) * 0.28, field(6) * 0.85 - 0.55),
        )
        canvas = Paint(blur(rgb, 5), rng)
        canvas.guide = rgb
        self.count = []
        # A shallow, recessed pool should keep horizontal paint and a quiet core.
        pools = (shadow[ids] > 0) & (value < 115) & (chroma > 15)
        angle[pools] = 0.0
        canvas.pools = pools
        for length, width, pitch, opacity, pickup in [
            (96, 38, 26, 0.72, 0.30),
            (52, 19, 13, 0.78, 0.16),
            (26, 9, 6, 0.93, 0.09),
            (13, 4, 3, 0.94, 0.06),
            (6, 2, 1.7, 0.96, 0.035),
        ]:
            step = max(1, round(pitch * scale))
            yy, xx = np.mgrid[:h:step, :w:step].reshape(2, -1)
            xx = np.minimum(w - 1, xx + rng.integers(step, size=len(xx)))
            yy = np.minimum(h - 1, yy + rng.integers(step, size=len(yy)))
            valid = np.ones(len(xx), bool)
            if width <= 9:
                valid = (contrast[yy, xx] > (0.7 if width == 9 else 1.35)) & (
                    dist[yy, xx] < width * 1.6
                )
            count = 0
            for j in rng.permutation(np.flatnonzero(valid)):
                a, b = int(xx[j]), int(yy[j])
                if width <= 9 and np.max(abs(canvas.rgb[b, a] - rgb[b, a])) < 20:
                    continue
                direction = (
                    angle[b, a]
                    + rng.normal(0, 0.14)
                    + (math.pi if rng.random() < 0.5 else 0)
                )
                tint = rgb[b, a] + rng.normal(0, 2.8)
                canvas.pull(
                    a,
                    b,
                    direction,
                    length * scale * rng.uniform(0.68, 1.34),
                    width * scale,
                    tint,
                    opacity,
                    pickup,
                    0.35 if width > 9 else 0.6,
                )
                count += 1
            self.count.append(count)
        # Recover exposed islands missed by the spacing of broad strokes.
        err = np.max(abs(canvas.rgb - rgb), axis=2)
        yy, xx = np.where(
            (err > 38)
            & (dist > 1.4)
            & (err == cv2.dilate(err, np.ones((5, 5), "uint8")))
        )
        for a, b in zip(xx, yy):
            canvas.pull(
                a, b, angle[b, a], scale * 8, scale * 4, rgb[b, a], 0.96, 0.04, 0.5
            )
        # Scumble the outer edge while the shadow is still wet.
        yy, xx = np.where((cool > 0.12) & (dist < 1.5) & (spread < 0.58))
        for j in rng.permutation(len(xx))[:: max(1, round(13 * scale))]:
            a, b = int(xx[j]), int(yy[j])
            canvas.pull(
                a,
                b,
                angle[b, a] + 0.26,
                scale * 36,
                scale * 13,
                rgb[b, a],
                0.52,
                0.42,
                0.16,
            )
        cuts = finish(
            canvas, ids, dist, angle, warm, value, backdrop, cast, slope, scale
        )
        self.count.append(cuts)
        # Matte body paint. Compress the shoulder before adding tiny reflections.
        # Keep relief as low-contrast diffuse modelling, with no specular term.
        gy, gx = np.gradient(blur(canvas.relief, 1.6))
        canvas.rgb += (np.clip((gx + gy) * scale, -0.5, 0.5) * 6)[:, :, None]
        peak = canvas.rgb.max(axis=2, keepdims=True)
        shoulder = 211 + 29 * np.tanh(np.maximum(peak - 211, 0) / 29)
        canvas.rgb *= np.minimum(1, shoulder / np.maximum(peak, 1))
        # Reassert narrow facets along their centre lines after broad paint.
        for i, op in enumerate(self.ops, 1):
            if op["kind"] != "fill" or len(op["points"]) != 4:
                continue
            pts = np.float32(op["points"]) * np.float32([w, h])
            box = cv2.minAreaRect(pts)
            small, long = sorted(box[1])
            if small > scale * 11 or long < scale * 11 or long < small * 4:
                continue
            center = np.mean(pts, axis=0)
            a = math.radians(box[2] + (90 if box[1][0] < box[1][1] else 0))
            for u in np.linspace(-0.4, 0.4, 7):
                x, y = np.rint(
                    center + long * u * np.array([math.cos(a), math.sin(a)])
                ).astype(int)
                if not (
                    0 <= x < w
                    and 0 <= y < h
                    and original_ids[y, x] == i
                    and original_rgb[y, x].mean() > 145
                    and np.ptp(original_rgb[y, x]) < 34
                ):
                    continue
                canvas.pull(
                    x,
                    y,
                    a,
                    long * 0.32,
                    max(1.8 * scale, small * 1.28),
                    [88, 76, 83],
                    0.94,
                    0.12,
                    0.4,
                )
                if abs(u - 0.27) < 0.03 and long > 30 * scale:
                    canvas.pull(
                        x,
                        y - small * 0.38,
                        a,
                        long * 0.21,
                        max(1.4 * scale, small * 0.46),
                        [255, 247, 217],
                        0.98,
                        0.05,
                        0.8,
                    )
        self.accents(canvas, ids, value, scale)
        return Image.fromarray(np.clip(canvas.rgb, 0, 255).astype("uint8"))

    def accents(self, canvas, ids, value, scale):
        hits = 0
        lit = []
        w, h = self.size
        for i, op in enumerate(self.ops, 1):
            if oval(op) is None:
                continue
            l, t, r, b = oval(op)
            rx, ry = (r - l) * w / 2, (b - t) * h / 2
            if rx > 14 * scale and ry > rx * 0.85 and ry < rx * 1.65:
                # Small broken catchlight on a curved glazed rim.
                u, v = (l + r) * w / 2 + rx * 0.51, (t + b) * h / 2 - ry * 0.67
                ix, iy = min(w - 1, round(u)), min(h - 1, round(v))
                if (
                    ids[iy, ix] == i
                    and 146 < value[iy, ix] < 207
                    and canvas.guide[iy, ix, 0] - canvas.guide[iy, ix, 2] > 45
                ):
                    canvas.pull(
                        u,
                        v,
                        0.67,
                        9 * scale,
                        3.7 * scale,
                        [275, 263, 225],
                        1.15,
                        0,
                        1.2,
                    )
                    hits += 1
            if rx < 16 * scale or ry > rx * 0.7:
                continue
            if ry < scale * 6:
                continue
            # Reserve hot marks for recessed dark pools and their visible rims.
            cx, cy = round((l + r) * w / 2), round((t + b) * h / 2)
            core = value[
                max(0, cy - round(0.4 * ry)) : cy + round(0.4 * ry) + 1,
                max(0, cx - round(0.66 * rx)) : cx + round(0.66 * rx) + 1,
            ]
            if not core.size or np.percentile(core, 35) > 140 or ry / rx > 0.43:
                continue
            for theta in (1.35, 4.41):
                x, y = (
                    (l + r) * w / 2 + rx * 0.93 * math.cos(theta),
                    (t + b) * h / 2 + ry * 0.93 * math.sin(theta),
                )
                a, b0 = min(w - 1, round(x)), min(h - 1, round(y))
                # Follow the visible, displaced rim instead of its ideal ellipse.
                if ids[b0, a] != i:
                    for ratio in (0.98, 0.87, 0.82, 1.02):
                        px = round((l + r) * w / 2 + rx * ratio * math.cos(theta))
                        py = round((t + b) * h / 2 + ry * ratio * math.sin(theta))
                        if 0 <= px < w and 0 <= py < h and ids[py, px] == i:
                            x, a, y, b0 = px, px, py, py
                            break
                if ids[b0, a] != i or 85 < value[b0, a] < 181:
                    continue
                if value[b0, a] < 85 and theta < 3:
                    continue
                if any(
                    abs(x - u) < 38 * scale
                    and abs(y - v) < 36 * scale
                    and (value[b0, a] < 100) == dark
                    for u, v, dark in lit
                ):
                    continue
                lit.append((x, y, value[b0, a] < 100))
                direction = math.atan2(ry * math.cos(theta), -rx * math.sin(theta))
                length = min(34 * scale, rx * 0.31)
                canvas.pull(
                    x,
                    y,
                    direction,
                    length,
                    3.6 * scale,
                    [255, 223, 159],
                    0.84,
                    0.02,
                    1.1,
                )
                canvas.pull(
                    x,
                    y,
                    direction,
                    length * 0.38,
                    3.2 * scale,
                    [277, 271, 248],
                    1.2,
                    0,
                    1.5,
                )
                # A broken hot centre and a reflected fleck on the glazed edge.
                canvas.pull(
                    x - 2 * scale,
                    y - scale,
                    direction,
                    6 * scale,
                    3.6 * scale,
                    [294, 289, 274],
                    1.35,
                    0,
                    1.8,
                )
                canvas.pull(
                    x + length * 0.42,
                    y + scale,
                    direction,
                    4 * scale,
                    2.5 * scale,
                    [269, 252, 214],
                    1.1,
                    0,
                    1.4,
                )
                hits += 1
        self.count.append(hits)
