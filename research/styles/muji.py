"""Per-stroke ink engine. Coordinates and widths are in 512 units per short edge."""

import zlib

import cv2 as cv
import numpy as np
from PIL import Image

from planning import stroke_width


class Pen:
    def __init__(self, size, style, seed):
        self.size = size
        self.style = style
        self.seed = seed
        self.scale = max(1.5, min(size) / 512 * 1.35)
        self.k = 512 / min(size)
        self.sheet = np.zeros(
            (
                round(size[1] * self.k * self.scale),
                round(size[0] * self.k * self.scale),
            ),
            np.uint8,
        )

    def stroke(self, points, width, label="", mode="line"):
        p = np.asarray(points, dtype="f")
        if not len(p):
            return
        w = np.broadcast_to(np.asarray(width, dtype="f"), (len(p),))
        ds = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
        length = ds[-1]
        rng = np.random.default_rng(self.seed + zlib.crc32(label.encode()))
        avg = float(np.mean(w))
        step = max(0.68, min(1.7, avg * 0.135))
        n = max(1, int(np.ceil(length / step)) + 1)
        t = np.linspace(0, length, n)

        def noise(period):
            knots = max(2, int(length / period) + 2)
            return np.interp(t, np.linspace(0, length, knots), rng.normal(size=knots))

        base = np.interp(t, ds, w)
        pressure = np.clip(
            1 + self.style["pressure"] * (noise(18) * 0.121 + noise(3) * 0.061),
            0.65,
            1.33,
        )
        if length > 12:
            pressure *= 0.89 + 0.11 * np.clip(np.minimum(t, length - t) / 6, 0, 1)
        pos = np.vstack(
            [
                np.interp(t, ds, q)
                + self.style.get("wander", 1)
                * np.minimum(base / 8, 1)
                * (noise(27) * 0.83 + noise(5) * 0.37 + noise(1.9) * 0.42)
                for q in p.T
            ]
        ).T
        radius = base * 0.5 * pressure
        spread = self.style["tooth"] * np.minimum(base / 6, 1)
        # A pressure-sensitive round core and two offset bristle groups per contact.
        tangent = np.gradient(pos, axis=0) if n > 1 else np.array([[1.0, 0.0]])
        normal = (
            tangent[:, ::-1]
            * [-1, 1]
            / np.maximum(np.linalg.norm(tangent, axis=1)[:, None], 0.01)
        )
        contacts = []
        for side in [0, -1, 1]:
            ctr = (
                pos
                if not side
                else pos
                + normal
                * (side * (radius * 0.70 + spread * noise(1.6) * 0.61))[:, None]
            )
            rad = radius if not side else radius * 0.27
            flow = rng.integers(
                max(
                    0,
                    255 - round((7 if not side else 79) * self.style["grain"] / 0.033),
                ),
                256,
                n,
            )
            d = np.rint(
                np.column_stack(
                    [
                        ctr * self.scale * 16,
                        np.maximum(0.36, rad) * self.scale * 16,
                        flow,
                    ]
                )
            ).astype(int)
            contacts.append(d)
        d = np.concatenate(contacts)
        # Stamp bristles first to leave the body of the stroke saturated.
        for x, y, r, opacity in np.roll(d, -n, axis=0).tolist():
            cv.circle(
                self.sheet,
                (x, y),
                r,
                0 if mode == "reserve" else opacity,
                -1,
                cv.LINE_AA,
                4,
            )

    def region(self, pts, solid, label, width):
        p = np.asarray(pts, dtype="f")
        if len(p) < 3:
            return
        cv.fillPoly(
            self.sheet, [np.rint(p * self.scale).astype("int32")], 0, cv.LINE_AA
        )
        if solid:
            # Wet parallel passes, with endpoints backed off from the silhouette.
            a, b = p, np.roll(p, -1, axis=0)
            lo, hi = p[:, 1].min(), p[:, 1].max()
            pitch = max(1.1, min(5, width * 0.6, (hi - lo) / 3))
            for i, y in enumerate(np.arange(lo + pitch * 0.55, hi, pitch)):
                cross = (a[:, 1] > y) != (b[:, 1] > y)
                aa, bb = a[cross], b[cross]
                xs = np.sort(
                    aa[:, 0]
                    + (y - aa[:, 1]) * (bb[:, 0] - aa[:, 0]) / (bb[:, 1] - aa[:, 1])
                )
                for x, u in zip(xs[::2], xs[1::2]):
                    pad = min((u - x) * 0.48, pitch * 0.63)
                    self.stroke(
                        [(x + pad, y), (u - pad, y)],
                        min(max(1, u - x), pitch * 2.45),
                        label + f"/fill{i}",
                        "hatch",
                    )
        self.stroke(np.vstack([p, p[0]]), width * 0.83, label, "outline")

    def image(self):
        im = Image.new("RGBA", self.size, self.style["ink"])
        im.putalpha(
            Image.fromarray(self.sheet).resize(self.size, Image.Resampling.LANCZOS)
        )
        return im


def plan(doc, style):
    brush = style["brush"]
    painted = {}
    for op in doc["operations"]:
        role = op["color_role"]
        dark = painted.get(op["under"], False)
        if role == "blush" and op["feature"] in ("cheek", "blush"):
            op["omit"] = True
        if op["kind"] == "surface":
            span = min(op["bounds"][2:])
            width = min(brush["outline"], max(brush["detail"], span * 0.22))
            if role == "glint":
                mode = "reserve"
                op["omit"] |= not dark
            elif role in ("ink", "patch", "shade", "leaf") or (
                op["purpose"] == "symbol" and not dark
            ):
                mode = "solid"
            else:
                mode = "outline"
            op["pen"] = min(width, span * 0.36) if mode == "solid" else width
        else:
            width = max(brush["minimum"], op["width"] * brush["stroke"])
            op["pen"] = stroke_width(op, doc["size"], width)
            mode = "reserve" if dark and op["purpose"] != "structure" else "line"
            if mode == "reserve" and op["purpose"] == "symbol":
                op["pen"] = max(op["pen"], min(1.55 * 512 / doc["size"], width * 2.6))
        op["mode"] = mode
        painted[op["id"]] = not op["omit"] and mode in ("solid", "line")


def apply(doc, style, size, seed):
    pen = Pen((size, size), style, seed)
    for op in doc["operations"]:
        p = op["points"]
        mode = op["mode"]
        if op["kind"] == "line":
            pen.stroke(p, op["pen"], op["id"], mode)
        elif mode == "reserve":
            cv.fillPoly(
                pen.sheet,
                [np.rint(np.array(p) * pen.scale).astype("int32")],
                0,
                cv.LINE_AA,
            )
        else:
            pen.region(p, mode == "solid", op["id"], op["pen"])
    return pen.image()
