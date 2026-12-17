"""Native gallery backend. Load only the requested medium."""

from .expressive import Painter, flat


class Gallery:
    def __init__(self, descriptor, size, seed):
        self.painterly = True
        self.palette = descriptor["native_style"]["palette"]
        self.aliases = descriptor["aliases"]
        key = descriptor["id"]
        if key == "monet_water_lilies":
            from .monet_water_lilies import Impression

            self.medium = Impression(descriptor, size, seed, False)
        elif key == "denis_krupchatnikov":
            from .denis_krupchatnikov import Oil

            self.medium = Oil(descriptor, size, seed)
        else:
            self.medium = Painter(descriptor, size, seed)

    def apply(self, op):
        self.medium.apply(op)

    def apply_glyph(self, op):
        self.medium.apply(op)

    def snapshot(self):
        use_flat = flat.get() or not self.painterly
        token = flat.set(use_flat)
        try:
            self.medium.flat = use_flat
            image = self.medium.snapshot()
            m = self.medium
            paper = m.ids == 0
            glyphs = not isinstance(m, Painter) and any(
                "glyph_weight" in op for op in m.ops
            )
            if not paper.any() and not glyphs:
                return image
            import numpy as np
            from PIL import Image

            pixels = np.asarray(image).copy()
            if paper.any():
                pixels[paper] = self.palette[self.aliases["paper"]]
            if glyphs:
                colors = np.float32(
                    [self.palette[self.aliases["paper"]]]
                    + [
                        self.palette[self.aliases.get(op["pigment"], op["pigment"])]
                        for op in m.ops
                    ]
                )
                weights = np.float32([1] + [op.get("glyph_weight", 1) for op in m.ops])
                mask = weights[m.ids] != 1
                ids = m.ids[mask]
                pixels[mask] = (
                    colors[ids] + (pixels[mask] - colors[ids]) * weights[ids, None]
                )
            return Image.fromarray(pixels)
        finally:
            flat.reset(token)

    def inspect_state(self):
        state = self.medium.inspect_state()
        state["painterly"] = not self.medium.flat
        return state
