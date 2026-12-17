"""Per-frame pigment deposition. Height and wetness are independent of colour."""

import math

import cv2
import numpy as np
from PIL import Image, ImageDraw


class Film:
    def __init__(self, size, style):
        self.style = style
        self.height = Image.new("L", size)
        self.wet = Image.new("L", size)
        self.pile, self.moisture, self.hairs = {
            "catherinecordasco": (15, 0.63, 3),
            "kitagishi": (25, 0.21, 4),
            "lashley": (82, 0.72, 5),
            "cezanne": (48, 0.52, 4),
            "gordonhunt": (65, 0.31, 1),
            "kurtis": (31, 0.71, 3),
            "garybunt": (47, 0.34, 6),
            "riona": (13, 0.87, 2),
            "saitou": (9, 0.03, 5),
        }[style]

    def begin(self):
        self.wet = self.wet.point(lambda a: round(a * 0.54))
        self.heights = ImageDraw.Draw(self.height)
        self.moist = ImageDraw.Draw(self.wet)
        self.depth = self.height.load()
        self.water = self.wet.load()

    def deposit(self, draw, x, y, length, width, theta, color, load, r):
        dx, dy = math.cos(theta), math.sin(theta)
        pressure = r.uniform(0.62, 1.12) * load
        rise = round(self.pile * pressure)
        depth = min(255, self.depth[x, y] + rise)
        wet = min(255, round(self.water[x, y] * 0.48 + pressure * self.moisture * 209))

        # The beginning of the stroke is narrow. The belly presses down;
        # the end breaks into individual hairs as the pressure releases.
        def pt(u, v):
            return (
                x + length * u * dx - width * v * dy,
                y + length * u * dy + width * v * dx,
            )

        tip = r.uniform(0.36, 0.59)
        path = [
            pt(-0.47, 0.16),
            pt(-0.22, 0.46),
            pt(0.26, 0.4),
            pt(tip, 0.17),
            pt(0.45, -0.15),
            pt(0.05, -0.49),
            pt(-0.33, -0.37),
        ]
        self.heights.polygon(path, fill=depth)
        self.moist.polygon(path, fill=wet)
        if width < 2.1 or length < 4:
            return
        for k in range(self.hairs):
            v = (k + r.random()) / self.hairs - 0.5
            a, b = r.uniform(-0.65, -0.25), r.uniform(0.31, 0.76)
            shade = r.uniform(-23, 24)
            rgb = tuple(min(255, max(0, round(c + shade))) for c in color)
            draw.line(
                [pt(a, v * 0.63), pt(0.06, v), pt(b, v + r.uniform(-0.12, 0.12))],
                fill=rgb + (round(130 * pressure),),
                width=max(1, round(width * 0.066)),
            )

    def finish(self, rgb, unit, rng):
        height = np.asarray(self.height, np.float32) / 255
        wet = np.asarray(self.wet, np.float32) / 255
        smooth = cv2.GaussianBlur(height, (0, 0), max(0.55, 0.86 * unit))
        light = -cv2.Sobel(smooth, -1, 1, 0) * 0.46 - cv2.Sobel(smooth, -1, 0, 1) * 0.76
        rgb += np.clip(light * (14 + wet * 9), -13, 16)[..., None]
        h, w = height.shape
        if self.style == "riona":
            y, x = np.ogrid[:h, :w]
            # Woven support shows through the thin glazes.
            pitch = max(2.8, 4.7 * unit)
            warp = np.sin(6.283 * x / pitch + 0.14 * np.sin(y * 0.16))
            weft = np.cos(6.283 * y / (1.11 * pitch) + 0.11 * np.cos(x * 0.21))
            rgb += ((warp * 4 + weft * 3 + warp * weft * 3) * (1 - height))[..., None]
        if self.style in ("saitou", "garybunt"):
            grain = rng.standard_normal((h, w), dtype=np.float32)
            tooth = cv2.GaussianBlur(grain, (0, 0), max(0.45, unit * 0.75))
            if self.style == "saitou":
                # Paper recesses retain exposed lighter fibres after a dry pass.
                rgb += (
                    (grain * 2.2 + tooth * 10 + np.maximum(grain - 1.35, 0) * 11)
                    * (1 - height)
                )[..., None]
            else:
                rgb += ((grain * 3 + tooth * 7) * (1 - height))[..., None]
        return rgb
