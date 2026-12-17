"""Layered directional dry-brush marks from a semantic colour study."""

import math
from .lily_accents import refine
import cv2
import numpy as np
from PIL import Image
from artstyle.media.study import visible_surfaces, SURFACES


class Impression:
    def __init__(self, d, size, seed, flat):
        self.size, self.seed, self.flat = size, seed, flat
        self.ops = []
        self.pal = d["native_style"]["palette"]
        self.alias = d["aliases"]
        self.count = []

    def apply(self, op):
        self.ops.append(op)

    def inspect_state(self):
        return dict(
            medium="monet_water_lilies",
            seed=self.seed,
            passes=self.count,
            flat=self.flat,
            accents=getattr(self, "accents", {}),
        )

    def snapshot(self):
        w, h = self.size
        labels, ids = visible_surfaces(self.ops, w, h, ownership=True)
        self.ids = ids
        names = ["paper"] + [op.get("pigment", "primary") for op in self.ops]
        pigments = np.float32([self.pal[self.alias.get(k, k)] for k in names])
        rgb = pigments[ids]
        if self.flat:
            return Image.fromarray(rgb.astype("uint8"))
        rng = np.random.default_rng(self.seed)
        scale = min(w, h) / 720

        def noise(n):
            return cv2.resize(
                rng.normal(size=(n, n)).astype("f"),
                (w, h),
                interpolation=cv2.INTER_CUBIC,
            )

        def blur(v, r):
            return cv2.GaussianBlur(v, (0, 0), max(0.5, r * scale))

        y, x = np.indices((h, w), dtype="f")
        wet = labels == SURFACES.index("water")
        mx = np.clip(
            np.rint(
                x
                + scale * (noise(25) * 2.8 + noise(100) * 0.94 + wet * noise(80) * 1.8)
            ),
            0,
            w - 1,
        ).astype(int)
        my = np.clip(
            np.rint(y + scale * (noise(26) * 2 + noise(96) * 0.8)), 0, h - 1
        ).astype(int)
        rgb, labels, ids = rgb[my, mx], labels[my, mx], ids[my, mx]
        water = labels == SURFACES.index("water")
        veg = labels == SURFACES.index("vegetation")
        lum = rgb.mean(2)
        gy, gx = np.gradient(blur(lum, 3.6))
        edge = np.hypot(gx, gy) * scale
        turn = np.arctan2(gy, gx) + math.pi / 2
        movement = noise(10) * 0.8 + noise(25) * 0.35
        flow = np.where(
            water, 0.19 * movement, np.where(veg, 1.2 + movement, movement * 0.62)
        )
        flow = np.where(edge > 1.65, turn, flow)
        # Broken colour: violet and citron, rose and blue-green meet within each mass.
        rgb += noise(10)[:, :, None] * np.float32([13, 9, -6]) + noise(23)[
            :, :, None
        ] * np.float32([7, -5, 7])
        rgb = rgb * 0.83 + rgb.mean(2, keepdims=True) * 0.17
        rgb = rgb * 0.93 + np.float32([151, 158, 173]) * 0.07
        # Scumble distant planes; keep stronger contrasts on near edges.
        sky = labels == SURFACES.index("sky")
        far = np.clip(1 - y / h, 0, 1) * np.where(veg, 0.24, 1.0)
        haze = (0.17 * far + 0.07 * sky)[:, :, None]
        rgb = rgb * (1 - haze) + np.float32([191, 188, 199]) * haze
        focus = blur(np.clip((np.ptp(rgb, axis=2) - 23) / 50, 0, 1), 5)
        canvas = blur(rgb, 12)
        cache = {}

        def brush(r, k, variant):
            key = (r, k, variant)
            if key in cache:
                return cache[key]
            gen = np.random.default_rng(variant + 701)
            Y, X = np.mgrid[-r : r + 1, -r : r + 1].astype("f") / r
            a = k * math.pi / 32
            u = X * math.cos(a) + Y * math.sin(a)
            v = (Y * math.cos(a) - X * math.sin(a)) * gen.uniform(2.5, 4.6)
            v += gen.uniform(-1.4, 1.4) * (u * u - 0.17) + 0.08 * np.sin(6 * u)
            hair = gen.normal(size=42).astype("f")[
                np.clip(((v + 1) * 21).astype(int), 0, 41)
            ]
            tip = 0.9 - 0.28 * v * v + 0.095 * hair
            m = np.clip((tip - abs(u)) * 5, 0, 1) * np.clip(
                (1 - abs(v) - 0.28 * u * u + 0.055 * hair) * 5, 0, 1
            )
            m *= np.clip(
                0.91 + hair * 0.14 + gen.normal(0, 0.065, u.shape) - 0.17 * u, 0, 1
            )
            cache[key] = (m[:, :, None], (hair * 2.5 + v * 6)[:, :, None])
            return cache[key]

        self.count = []
        for radius, pitch, strength in [
            (54, 18, 0.83),
            (28, 9, 0.84),
            (14, 5, 0.88),
            (8, 3.5, 0.85),
            (4.6, 2.25, 0.77),
        ]:
            step = max(1, round(pitch * scale))
            yy, xx = np.mgrid[:h:step, :w:step].reshape(2, -1)
            xx = np.minimum(w - 1, xx + rng.integers(step, size=len(xx)))
            yy = np.minimum(h - 1, yy + rng.integers(step, size=len(yy)))
            sel = np.ones(len(xx), bool)
            if radius < 20:
                sel = (edge[yy, xx] > 2.1) | (
                    rng.random(len(xx)) < (0.21 if radius > 10 else 0.017)
                )
            n = 0
            for i in rng.permutation(np.flatnonzero(sel)):
                a, b = int(xx[i]), int(yy[i])
                if (
                    radius < 10
                    and np.max(abs(canvas[b, a] - rgb[b, a]))
                    < 47 - 19 * focus[b, a] + 10 * far[b, a]
                ):
                    continue
                r = max(
                    2, round(radius * scale * (0.78 if rng.random() < 0.44 else 1.12))
                )
                angle = flow[b, a] + rng.normal(
                    0, 0.14 if edge[b, a] > 1.6 or water[b, a] else 0.36
                )
                alpha, dye = brush(
                    r, round(angle * 32 / math.pi) % 32, int(rng.integers(5))
                )
                l, t = max(a - r, 0), max(b - r, 0)
                patch = canvas[t : b + r + 1, l : a + r + 1]
                ph, pw = patch.shape[:2]
                sl = np.s_[t - b + r : t - b + r + ph, l - a + r : l - a + r + pw]
                tone = (
                    rgb[b, a]
                    + rng.normal(0, 6)
                    + rng.normal(0, 1) * np.float32([7, 2, -7])
                    + rng.normal(0, 1) * np.float32([4, -4, 3])
                )
                patch += (tone + dye[sl] - patch) * (alpha[sl] * strength)
                n += 1
            self.count.append(n)
        paper = noise(max(20, int(min(h, w) * 0.48)))
        self.accents = refine(canvas, ids, self.ops, pigments, scale, paper, self.seed)
        air = blur(np.clip(0.12 + 0.14 * far - 0.13 * focus, 0.025, 0.27), 4)[
            :, :, None
        ]
        canvas = canvas * (1 - air) + np.float32([154, 162, 176]) * air
        weave = (
            np.sin(x * 2.14 / scale) + np.sin(y * 2.47 / scale)
        ) * 1.27 + rng.normal(0, 1.75, (h, w))
        return Image.fromarray(
            np.clip(canvas + weave[:, :, None], 0, 255).astype("uint8")
        )
