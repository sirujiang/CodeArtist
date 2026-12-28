"""Helpers for a 3:2 CodeArtist Research scene. Paths use page coordinates, never sampled pixels."""

from contextlib import contextmanager
from math import cos, radians, sin

import numpy as np
from prototypes import Drawing

# Assign semantic roles to native pigments so other renderers can reinterpret them.
PIGMENTS = {
    "edge": ("594741", "ink"),
    "soft": ("8f766d", "shade"),
    "chalk": ("fffaf1", "glint"),
    "milk": ("fcf1e6", "cream"),
    "cream": ("f7e6d9", "cream"),
    "pearl": ("e9d8cf", "cream"),
    "putty": ("d8c4bb", "skin"),
    "taupe": ("bcaaa4", "skin"),
    "blush": ("edaf9f", "blush"),
    "mouth": ("ad7268", "accent"),
    "fur": ("71656a", "patch"),
    "tuft": ("887573", "patch"),
    "slate": ("5a545e", "shade"),
    "deep": ("474550", "shade"),
    "pupil": ("393639", "ink"),
    "navy": ("444b64", "shade"),
    "shadow": ("363b51", "shade"),
    "blue": ("59607a", "secondary"),
    "beret": ("626780", "secondary"),
    "lilac": ("a29aa6", "base"),
    "paint": ("8593b8", "water"),
    "sky": ("a9bada", "water"),
    "mist": ("c8d0df", "base"),
    "azure": ("6b7b9c", "secondary"),
    "oak": ("e2b898", "gold"),
    "cedar": ("c39d82", "gold"),
    "wood": ("aa8975", "skin"),
    "bark": ("947363", "shade"),
    "maple": ("f8d7b8", "gold"),
    "brass": ("cab49d", "gold"),
}


class Page(Drawing):
    def __init__(self):
        super().__init__("studio", {k: v[0] for k, v in PIGMENTS.items()})
        self.scene.update(category="illustration", aspect=[3, 2])
        self.clipping = None

    @contextmanager
    def inside(self, uid):
        old, self.clipping = self.clipping, uid
        try:
            yield
        finally:
            self.clipping = old

    def add(
        self,
        name,
        tone,
        path,
        width=0,
        edge=0,
        alpha=1,
        rough=0,
        pen="edge",
        detail=False,
        role=None,
        pressure=0.1,
    ):
        if tone not in self.palette:
            self.palette[tone] = tone
        default = PIGMENTS.get(tone, (tone, "base"))[1]
        self.draw(name, tone, path, width, purpose="ornament" if detail else None)
        op = self.scene["operations"][-1]
        op.update(
            color_role=role or default,
            fine=detail,
            pigment=tone,
            edge=edge / 3,
            opacity=alpha,
            tooth=rough / 3,
            pressure=pressure,
            nib=list(bytes.fromhex(self.palette.get(pen, pen))),
            clip=self.clipping,
        )
        return op["id"]

    def f(self, name, tone, path, edge=2, **kw):
        return self.add(name, tone, path, edge=edge, **kw)

    def p(self, tone, path, alpha=1, rough=0.35, **kw):
        return self.add(
            "glaze", tone, path, alpha=alpha, rough=rough, detail=True, **kw
        )

    def l(self, tone, path, width=1.6, alpha=1, **kw):
        return self.add(
            "stroke", tone, path, width / 15.36, alpha=alpha, detail=True, **kw
        )

    def e(self, name, tone, x, y, rx, ry, angle=0, edge=0, **kw):
        a = np.linspace(0, 2 * np.pi, 48, endpoint=False)
        u, v = rx * np.cos(a), ry * np.sin(a)
        c, s = cos(radians(angle)), sin(radians(angle))
        return self.add(
            name, tone, np.c_[x + c * u - s * v, y + s * u + c * v], edge=edge, **kw
        )

    def dab(self, tone, x, y, rx, ry, angle=0, alpha=1, tooth=1):
        return self.e(
            "dab", tone, x, y, rx, ry, angle, detail=True, alpha=alpha, rough=tooth
        )
