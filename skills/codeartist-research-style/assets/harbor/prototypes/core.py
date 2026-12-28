"""Author closed surfaces and strokes in a 100-unit square."""

import math
import re
from contextlib import contextmanager

import numpy as np


def path(data):
    if not isinstance(data, str):
        return np.asarray(data, float)
    tokens = iter(re.findall(r"[CQ]|-?\d+(?:\.\d+)?", data))
    pts = []
    for t in tokens:
        if t in ("C", "Q"):
            p = np.array(
                [pts[-1]]
                + [
                    [float(next(tokens)), float(next(tokens))]
                    for _ in range(3 if t == "C" else 2)
                ]
            )
            for a in np.linspace(0, 1, 19)[1:]:
                q = p
                while len(q) > 1:
                    q = q[:-1] * (1 - a) + q[1:] * a
                pts.append(q[0])
        else:
            pts.append([float(t), float(next(tokens))])
    return np.array(pts)


class Drawing:
    def __init__(self, name, palette):
        self.scene = {"space": 512, "operations": []}
        self.unit = 1
        self.name = name
        self.palette = palette
        self.matrix = np.eye(3)
        self.groups = ()
        self.counts = {}
        self.keys = set()

    @contextmanager
    def group(self, x=0, y=0, angle=0, flip=1, scale=1, *, key=None):
        a = math.radians(angle)
        c = math.cos(a) * scale
        s = math.sin(a) * scale
        old = self.matrix
        parent = self.groups
        if key is not None:
            self.groups += (str(key),)
        self.matrix = old @ np.array([[flip * c, -s, x], [flip * s, c, y], [0, 0, 1]])
        try:
            yield
        finally:
            self.matrix = old
            self.groups = parent

    def draw(
        self,
        name,
        role,
        points,
        width=0,
        *,
        key=None,
        feature=None,
        purpose=None,
        material=None,
        scale_width=False,
    ):
        p = path(points) @ self.matrix[:2, :2].T + self.matrix[:2, 2]
        ops = self.scene["operations"]
        coords = (p / 100 * 512).tolist()
        feature = feature or name.lower()
        if key is None:
            stem = (self.groups, feature)
            index = self.counts.get(stem, 0)
            self.counts[stem] = index + 1
            key = f"{feature}:{index}"
        uid = "/".join((*self.groups, str(key)))
        if uid in self.keys:
            raise ValueError(f"duplicate drawing key: {uid}")
        self.keys.add(uid)
        pen_scale = math.hypot(*self.matrix[:2, 0]) if scale_width else self.unit
        ops.append(
            {
                "id": uid,
                "group": list(self.groups),
                "feature": feature,
                "purpose": purpose,
                "material": material,
                "kind": "line" if width else "surface",
                "part": name,
                "points": coords,
                "width": width * 5.12 * pen_scale if width else 5.12,
                "color_role": role,
                "source_color": list(bytes.fromhex(self.palette[role].lstrip("#"))),
            }
        )

    def line(self, name, points, w=1.35, role="ink", **meta):
        self.draw(name, role, points, w, **meta)

    def oval(self, name, role, x, y, w, h=None, **meta):
        a = np.linspace(0, 2 * np.pi, 56, endpoint=False)
        self.draw(
            name, role, np.c_[x + w * np.cos(a), y + (h or w) * np.sin(a)], **meta
        )

    def box(self, name, role, x, y, w, h, r, **meta):
        a = []
        for i, (u, v) in enumerate(
            [
                (x + w - r, y + r),
                (x + w - r, y + h - r),
                (x + r, y + h - r),
                (x + r, y + r),
            ]
        ):
            a.extend(
                (u + r * math.cos(t), v + r * math.sin(t))
                for t in np.linspace((i - 1) * math.pi / 2, i * math.pi / 2, 10)
            )
        self.draw(name, role, a, **meta)


def eye(d, x, y, r=2.4):
    d.oval("eye", "ink", x, y, r, r * 1.12)
    d.oval("catchlight", "glint", x - r * 0.32, y - r * 0.37, r * 0.27)


def muzzle(d, x, y):
    with d.group(x, y):
        d.draw("nose", "ink", "-3 0 Q-3 -2 0 -2 Q3 -2 3 0 Q0 4 -3 0")
        d.line("smile", "-5 2 Q-2 5 0 1 Q2 5 5 2", 1.75)
