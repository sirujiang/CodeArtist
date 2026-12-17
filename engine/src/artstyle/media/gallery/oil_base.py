"""Warm oil study. Paint from visible operation geometry and planned pigments."""

import numpy as np
from PIL import Image


class Oil:
    def __init__(self, descriptor, size, seed):
        self.profile = descriptor
        self.size, self.seed, self.ops = size, seed, []
        self.pal = descriptor["native_style"]["palette"]
        self.count = []

    def apply(self, op):
        self.ops.append(op)

    def inspect_state(self):
        return dict(
            medium=self.profile["id"],
            display_name=self.profile["display_name"],
            passes=self.count,
            seed=self.seed,
        )

    def snapshot(self):
        from artstyle.media.study import visible_surfaces

        w, h = self.size
        _, ids = visible_surfaces(self.ops, w, h, ownership=True)
        self.ids = ids
        names = ["p8"] + [o.get("pigment", "primary") for o in self.ops]
        rgb = np.float32([self.pal[self.profile["aliases"].get(k, k)] for k in names])[
            ids
        ]
        if getattr(self, "flat", False):
            return Image.fromarray(rgb.astype("uint8"))
        return self.paint(rgb, ids)
