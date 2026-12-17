"""Local stroke proposals and short runs of loaded brushwork."""

import math
import random

import cv2
import numpy as np
from PIL import ImageDraw

from ..core.contracts import seed_for
from .cezanne.marks import tache
from .gordonhunt.marks import loaded_dab
from .kurtis.brush import broken_wave, oil_dab


def proposals(owners, ops, pitch, seed, stage):
    """Anchor the sampling grid at the original bounds, even during occlusion."""
    h, w = owners.shape
    counts = np.bincount(owners.ravel(), minlength=len(ops) + 1)
    # Maintain painter's order between shapes, vary it within small patches.
    for index, op in enumerate(ops, 1):
        if not counts[index]:
            continue
        if "box" in op:
            x0, y0, x1, y1 = op["box"]
        else:
            pts = np.asarray(op["points"])
            x0, y0 = pts.min(axis=0)
            x1, y1 = pts.max(axis=0)
        pad = round(op.get("width", 3) * w / 2000) + 1 if op["kind"] == "stroke" else 0
        left, top = round(x0 * w) - pad, round(y0 * h) - pad
        cols = max(1, math.ceil(((x1 - x0) * w + 2 * pad) / pitch))
        rows = max(1, math.ceil(((y1 - y0) * h + 2 * pad) / pitch))
        key = seed_for(seed, str(stage) + "/" + op["id"])
        row, col = np.indices((rows, cols)).reshape(2, -1)
        # Hash the cell coordinates independently. Adding a column must
        # not change the random numbers of any existing stroke.
        bits = (row.astype(np.uint64) * 1000003 + col.astype(np.uint64))[:, None] ^ key
        bits = bits + np.arange(1, 5, dtype=np.uint64) * 0x9E3779B97F4A7C15
        bits = (bits ^ (bits >> 30)) * 0xBF58476D1CE4E5B9
        bits = (bits ^ (bits >> 27)) * 0x94D049BB133111EB
        jitter = ((bits ^ (bits >> 31)) >> 11) * (1.0 / (1 << 53))
        x = left + np.int32((col + 0.08 + 0.84 * jitter[:, 0]) * pitch)
        y = top + np.int32((row + 0.08 + 0.84 * jitter[:, 1]) * pitch)
        valid = (x >= 0) & (y >= 0) & (x < w) & (y < h)
        valid[valid] = owners[y[valid], x[valid]] == index
        tile = (row // 5) * ((cols + 4) // 5) + col // 5
        order = np.argsort(tile + jitter[:, 2])
        for i in order[valid[order]]:
            yield (
                int(x[i]),
                int(y[i]),
                key ^ (int(row[i]) * 1000003 + int(col[i])),
                (index, int(tile[i])),
                float(jitter[i, 3]),
            )


class Brush:
    """A short, local paint load. Pick up wet ground before laying the next stroke."""

    def __init__(self, style):
        self.carry, self.pickup, self.cost = {
            "garybunt": (0.35, 0.16, 0.24),
            "riona": (0.52, 0.32, 0.11),
            "saitou": (0.21, 0.03, 0.31),
            "catherinecordasco": (0.24, 0.16, 0.18),
            "kitagishi": (0.32, 0.08, 0.24),
            "lashley": (0.39, 0.27, 0.16),
            "cezanne": (0.42, 0.18, 0.17),
            "gordonhunt": (0.21, 0.05, 0.24),
            "kurtis": (0.34, 0.24, 0.14),
        }[style]
        self.patch = None
        self.load = 0.0
        self.reloads = 0

    def contact(self, patch, desired, under, pressure):
        if (
            self.patch != patch
            or self.load < 0.19
            or max(abs(self.paint[k] - desired[k]) for k in range(3)) > 66
        ):
            self.paint = desired
            self.patch = patch
            self.load = 1.0
            self.reloads += 1
        fade = (1 - self.load) * self.pickup
        paint = tuple(
            (1 - fade) * (self.carry * a + (1 - self.carry) * b) + fade * c
            for a, b, c in zip(self.paint, desired, under)
        )
        self.paint = tuple(
            (1 - self.pickup) * a + self.pickup * b for a, b in zip(paint, under)
        )
        opacity = 0.66 + 0.34 * self.load
        self.load -= self.cost * pressure
        return tuple(max(0, min(255, round(c))) for c in paint), opacity


def paint_pass(
    canvas,
    target,
    labels,
    owners,
    ops,
    style,
    seed,
    stage,
    settings,
    angle,
    edge,
    film=None,
):
    if film is None:
        from .film_layers import Film

        film = Film(canvas.size, style)
    w, h = canvas.size
    unit = w / 960
    step, length, width, density = settings
    pitch = max(1.25, step * unit)
    draw = ImageDraw.Draw(canvas, "RGBA")
    brush = Brush(style)
    film.begin()
    dry_pickup = brush.pickup
    pixels = canvas.load()
    # Reassess broad value errors at the working scale before each pass.
    radius = max(0.48, width * unit * 0.32)
    if stage:
        residual = cv2.GaussianBlur(
            target - np.asarray(canvas, np.float32), (0, 0), radius
        )
        error = np.max(np.abs(residual), axis=2)
        del residual
    r = random.Random(0)
    quiet = style in ("riona", "saitou", "kitagishi", "catherinecordasco")
    painted = total = 0
    for x, y, key, patch, chance in proposals(owners, ops, pitch, seed, stage):
        surface = labels[y, x]
        if surface in (0, 12):
            continue
        total += 1
        boundary = float(edge[y, x])
        # Maximum possible coverage is one. Reject impossible candidates
        # before reading the live canvas, without changing the accepted set.
        if stage and chance > density * (1.16 + 0.40 * boundary):
            continue
        under = pixels[x, y]
        aim = (float(target[y, x, 0]), float(target[y, x, 1]), float(target[y, x, 2]))
        if stage:
            live = max(
                abs(under[0] - aim[0]), abs(under[1] - aim[1]), abs(under[2] - aim[2])
            )
            need = 0.55 * float(error[y, x]) + 0.45 * live
            if quiet and surface in (1, 2) and need < 26:
                continue
            coverage = min(1.0, need / (18 if stage == 1 else 29))
            probability = density * (0.16 + coverage + 0.40 * boundary)
            if need < 2.5 or chance > probability:
                continue
        r.seed(key)
        size = unit * r.uniform(0.67, 1.42) * (1 - 0.52 * boundary)
        theta = float(angle[y, x]) + r.gauss(0, 0.14 if stage < 2 else 0.22)
        le, wi = length * size, width * size
        # Shorten the stroke at strong colour transitions across the brush axis.
        ux, uy = math.cos(theta), math.sin(theta)
        for sign in (-1, 1):
            xx = round(x + sign * 0.45 * le * ux)
            yy = round(y + sign * 0.45 * le * uy)
            if (
                0 <= xx < w
                and 0 <= yy < h
                and abs(float(target[yy, xx, 1]) - aim[1]) > 55
            ):
                le *= 0.69
        value = r.gauss(0, (14, 11, 6)[stage])
        temp = r.gauss(0, 1)
        if style == "gordonhunt":
            value *= 1.15 if surface in (1, 2) else 0.42
            temp *= 0.3
        if style == "lashley":
            if surface == 1:
                value *= 0.57
                temp *= 0.56
            else:
                temp *= 1.32
        if style == "kurtis":
            temp *= 0.64
        if style in ("riona", "saitou", "catherinecordasco", "kitagishi"):
            temp *= 0.24
            value *= 0.32
        if style == "garybunt":
            temp *= 0.47
            value *= 0.64
        # Cool and warm notes alternate across the planes. Do not amplify a
        # missed high-contrast edge into a complementary fringe.
        note = tuple(
            aim[k] + value + temp * t + 0.23 * max(-22, min(22, aim[k] - under[k]))
            for k, t in enumerate((14, 3, -11))
        )
        brush.pickup = dry_pickup * (0.54 + film.water[x, y] / 155)
        color, alpha = brush.contact(patch, note, under, size / unit)
        painted += 1
        if style == "catherinecordasco":
            from .catherinecordasco.marks import loaded_stroke

            loaded_stroke(draw, x, y, le, wi, theta, color + (round(159 * alpha),), r)
        elif style == "kitagishi":
            r.fast_video = True
            loaded_dab(canvas, x, y, le, wi, theta, color, r, round(210 * alpha))
        elif style == "lashley":
            from .lashley.marks import dab

            dab(canvas, x, y, le, color, theta, r)
        elif style in ("garybunt", "saitou", "riona"):
            dry = style == "saitou"
            if style == "riona" and surface == 1:
                theta *= 0.1
            tache(
                draw,
                x,
                y,
                theta,
                le,
                wi,
                np.asarray(color, float),
                round(alpha * (123 if dry else 181)),
                r,
            )
        elif style == "cezanne":
            tache(
                draw,
                x,
                y,
                theta,
                le,
                wi,
                np.asarray(color, float),
                round(240 * alpha),
                r,
            )
        elif style == "gordonhunt":
            r.fast_video = True
            loaded_dab(canvas, x, y, le, wi, theta, color, r, round(247 * alpha))
        elif surface == 2:
            broken_wave(canvas, x, y, le * 1.6, wi * 0.44, color, r, round(213 * alpha))
        else:
            oil_dab(
                canvas,
                x,
                y,
                le,
                wi * alpha,
                "#{:02x}{:02x}{:02x}".format(*color),
                theta,
                r,
            )
        film.deposit(draw, x, y, le, wi, theta, color, alpha, r)
    return {"proposed": total, "painted": painted, "reloads": brush.reloads}
