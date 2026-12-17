"""Shared operation rasterization and curved bristle deposition for RSI experiments."""

from contextvars import ContextVar

flat = ContextVar("flat", default=False)
from importlib import import_module
import numpy as np
import cv2 as cv
from PIL import Image
from artstyle.media.study import visible_surfaces

styles = ("starry_night", "the_scream")


oil_styles = (
    "harmony_in_red",
    "impression_sunrise",
    "woman_with_parasol",
    "goldfish",
    "cafe_terrace_at_night",
    "open_window",
    "jack_pine",
    "irises",
    "sunflowers",
    "luigi_loir",
)


def ramp(t, colors):
    c = np.float32([list(bytes.fromhex(s)) for s in colors.split()])
    return np.stack(
        [np.interp(t, np.linspace(0, 1, len(c)), v) for v in c.T], -1
    ).astype("f")


def blur(a, s):
    return cv.GaussianBlur(a, (0, 0), max(0.45, s))


def tangent(f):
    dy, dx = np.gradient(f)
    return np.arctan2(dx, -dy)


def optical(a, b, t):
    return a + (b - a) * t[..., None]


class Painter:
    def __init__(self, d, size, seed):
        self.d = d
        self.seed = seed
        self.size = size
        self.ops = []
        self.passes = []

    def apply(self, op):
        self.ops.append(op)

    def apply_glyph(self, op):
        self.ops.append(op)

    def inspect_state(self):
        return dict(style=self.d["id"], passes=self.passes, seed=self.seed)

    def noise(self, n, m):
        return cv.resize(
            self.rng.normal(size=(m, n)).astype("f"),
            self.size,
            interpolation=cv.INTER_CUBIC,
        )

    def snapshot(self):
        w, h = self.size
        self.u = w / 960
        self.rng = np.random.default_rng(self.seed)
        self.y, self.x = np.indices((h, w), dtype="f") / w
        self.s, self.ids = visible_surfaces(self.ops, w, h, ownership=True)
        self.sky = self.s == 1
        self.water = self.s == 2
        self.lights = self.s == 10
        self.graphics = self.s == 12
        pal = self.d["native_style"]["palette"]
        self.colors = np.float32(
            [
                pal[self.d["aliases"].get(k, k)]
                for k in ["paper"] + [o.get("pigment", "primary") for o in self.ops]
            ]
        )
        self.rgb = self.colors[self.ids]
        self.val = cv.cvtColor(self.rgb, cv.COLOR_RGB2GRAY) / 255
        self.passes = []
        boundaries = np.where(
            self.sky, -1, np.where(self.water, -2, self.ids.astype("f"))
        )
        edge = cv.dilate(boundaries, np.ones((3, 3), "uint8")) != cv.erode(
            boundaries, np.ones((3, 3), "uint8")
        )
        self.dist = cv.distanceTransform(np.uint8(~edge), cv.DIST_L2, 5) / self.u
        self.direction = tangent(blur(self.dist, 3 * self.u))
        self.paper = self.noise(w, h)
        module = import_module("." + self.d["id"], __package__)
        result = module.paint(self)
        if not flat.get():
            weights = np.float32([1] + [o.get("glyph_weight", 1) for o in self.ops])[
                self.ids
            ]
            result = optical(self.rgb, result, weights)
        return Image.fromarray(np.clip(result, 0, 255).astype("uint8"))

    def strokes(self, base, field, length, width, density, spread, contrast):
        h, w = self.s.shape
        u = self.u
        count = int(density * (w * h) / (length * width * u * u))
        r = self.rng
        x = r.uniform(0, w - 1, count).astype("f")
        y = r.uniform(0, h - 1, count).astype("f")
        xi = x.astype(int)
        yi = y.astype(int)
        theta = field[yi, xi] + r.normal(0, spread, count)
        steps = 8
        step = length * u * r.uniform(0.45, 1.6, count) / steps
        pts = []
        for sign in [-1, 1]:
            xx = x.copy()
            yy = y.copy()
            a = theta.copy()
            side = []
            for j in range(steps // 2):
                xx += sign * step * np.cos(a)
                yy += sign * step * np.sin(a)
                side.append(np.stack([xx, yy], -1))
                b = field[yy.astype(int).clip(0, h - 1), xx.astype(int).clip(0, w - 1)]
                a += 0.41 * np.sin(2 * (b - a))
            pts += side[::-1] + [np.stack([x, y], -1)] if sign < 0 else side
        paths = np.rint(np.stack(pts, 1)).astype("int32")
        widths = np.maximum(1, np.rint(r.uniform(0.4, 1.45, count) * width * u)).astype(
            int
        )
        shift = r.normal(0, contrast, (count, 1))
        colors = (
            (base[yi, xi] + shift + r.normal(0, contrast * 0.32, (count, 3)))
            .clip(0, 255)
            .astype("uint8")
        )
        layer = base.clip(0, 255).astype("uint8")
        for p, c, k in zip(paths, colors.tolist(), widths.tolist()):
            cv.polylines(layer, [p], False, c, k, cv.LINE_AA)
            if k >= 3:
                q = p[1:-1].copy()
                q[:, 1] -= k // 3
                cv.polylines(
                    layer, [q], False, [min(255, v + 18) for v in c], 1, cv.LINE_AA
                )
        self.passes.append(dict(strokes=count, width=width, length=length))
        return base + np.clip(layer.astype("f") - base, -contrast * 2.6, contrast * 2.6)
