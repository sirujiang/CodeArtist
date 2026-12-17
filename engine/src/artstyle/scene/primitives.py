"""Reusable native-media illustration authoring for dense, timed scenes.

World coordinates are 1000 x 562.5. All shapes are redrawn as native operations.
Camera motion is applied to geometry, never to a previously rendered bitmap.
"""

import math
from functools import lru_cache

import numpy as np
from PIL import ImageColor

from ..api import describe, render_document
from .forms import clip
from ..colors.reference import reference_guide
from .glyphs import glyph_contours

RGB = {
    "red": (184, 52, 55),
    "pink": (216, 145, 147),
    "orange": (215, 134, 58),
    "gold": (213, 184, 76),
    "yellow": (230, 208, 100),
    "green": (74, 117, 76),
    "leaf": (119, 151, 85),
    "deepgreen": (30, 68, 56),
    "blue": (61, 115, 149),
    "sky": (164, 198, 199),
    "navy": (29, 55, 89),
    "teal": (73, 145, 139),
    "cream": (235, 220, 184),
    "white": (241, 235, 218),
    "dark": (39, 42, 43),
    "brown": (118, 80, 52),
    "gray": (149, 153, 149),
    "purple": (118, 93, 138),
    "wood": (158, 119, 70),
}


@lru_cache(maxsize=32)
def binding(style):
    p = describe(style)
    pal = p["native_style"].get("palette", {})
    keys = (
        list(range(p["native_style"].get("legacy_palette_count", len(pal))))
        if isinstance(pal, list)
        else [k for k in pal if not k.startswith("noct_")]
    )

    def representative(value):
        if isinstance(value, str):
            return ImageColor.getrgb(value)
        if p.get("pigment_format") == "hex_families":
            return np.mean([ImageColor.getrgb(c) for c in value], axis=0)
        return value

    vals = np.array([representative(pal[k]) for k in keys])
    lookup = {}
    import cv2

    labs = cv2.cvtColor(vals.astype(np.float32)[None] / 255, cv2.COLOR_RGB2LAB)[0]
    guide = reference_guide(style)
    ref_labs = cv2.cvtColor(
        np.asarray(guide["sampled_palette"], dtype=np.float32)[None] / 255,
        cv2.COLOR_RGB2LAB,
    )[0]
    for k, rgb in RGB.items():
        target = cv2.cvtColor(
            np.array(rgb, dtype=np.float32).reshape(1, 1, 3) / 255, cv2.COLOR_RGB2LAB
        )[0, 0]
        delta = labs - target
        delta[:, 0] *= 0.45 if np.linalg.norm(target[1:]) > 15 else 1
        ref_delta = ref_labs - target
        ref_delta[:, 0] *= 0.45
        target_ref = ref_labs[int(np.linalg.norm(ref_delta, axis=1).argmin())]
        native_ref = labs - target_ref
        native_ref[:, 0] *= 0.45
        score = 0.8 * np.linalg.norm(delta, axis=1) + 0.2 * np.linalg.norm(
            native_ref, axis=1
        )
        lookup[k] = keys[int(score.argmin())]
    return (p, lookup, {k: list(v) for k, v in zip(keys, vals)})


def ellipse_points(x, y, rx, ry, angle=0, n=36):
    a = math.radians(angle)
    c, s = (math.cos(a), math.sin(a))
    return [
        [
            x + rx * math.cos(t) * c - ry * math.sin(t) * s,
            y + rx * math.cos(t) * s + ry * math.sin(t) * c,
        ]
        for t in np.linspace(0, math.tau, n, endpoint=False)
    ]


class Painter:
    def __init__(
        self,
        style,
        t=0,
        size=(1440, 810),
        seed=41,
        camera=(1, 0, 0),
        text_style_weight=0.65,
        text_screen_space=False,
    ):
        from .typography import weight

        self.text_style_weight = weight(text_style_weight)
        self.text_screen_space = bool(text_screen_space)
        self.style = style
        self.t = t
        self.size = size
        self.seed = seed
        self.camera = camera
        self.profile, self.colors, self.palette = binding(style)
        self.ops = []
        self.count = 0
        self.colors = dict(self.colors)
        if self.profile["backend"] in (
            "cezanne",
            "loaded_dabs",
            "migrated_native",
        ):
            self.colors.update({k: k for k in self.profile["native_style"]["palette"]})
        self.reference = reference_guide(style)

    def pigment(self, c):
        return self.colors.get(c, c)

    def neighbor(self, key, delta):
        if not self.palette:
            return key
        keys = list(self.palette)
        a = np.array([self.palette[k] for k in keys])
        target = np.clip(np.array(self.palette[key]) + delta, 0, 255)
        return keys[int(np.linalg.norm(a - target, axis=1).argmin())]

    def options(self, kind, color, material):
        from ..routing.brushes import native_options

        return native_options(self.profile, self.style, kind, self.pigment(color), material)

    def xy(self, points, material="paint"):
        z, dx, dy = self.camera
        out = []
        for x, y in points:
            if material in ("leaf", "flower", "cloth"):
                x += math.sin(self.t * 1.25 + x * 0.012 + y * 0.008) * 1.1
                y += math.sin(self.t * 0.9 + x * 0.009) * 0.55
            out.append(
                [
                    ((x - 500) * z + 500 + dx) / 1000,
                    ((y - 281.25) * z + 281.25 + dy) / 562.5,
                ]
            )
        return out

    def add(self, kind, color, material="paint", id=None, **kw):
        if id is None:
            self.count += 1
        ident = id or f"paint{self.count:05d}"
        opts = self.options(kind, color, material)
        opts.update(getattr(self, "_controls", {}).get(kind, {}))
        op = dict(id=ident, kind=kind, pigment=self.pigment(color), options=opts, **kw)
        if getattr(self, "_semantic", None):
            op["semantic"] = dict(self._semantic)
            if "object_id" in self._semantic:
                from ..colors.object_appearance import source_color

                op["semantic"]["source_color"] = source_color(self, color)
        self.ops.append(op)

    def poly(self, pts, c, mat="paint", id=None):
        if id is None:
            self.count += 1
            id = f"paint{self.count:05d}"
        p = self.xy(pts, mat)
        if not all((0 <= v <= 1 for q in p for v in q)):
            p = clip(p)
        if len(p) >= 3:
            self.add("fill", c, mat, id, points=p)

    def rect(self, x, y, w, h, c, mat="paint", id=None):
        self.poly([[x, y], [x + w, y], [x + w, y + h], [x, y + h]], c, mat, id)

    def ell(self, x, y, rx, ry, c, angle=0, mat="paint", id=None):
        self.poly(ellipse_points(x, y, rx, ry, angle), c, mat, id)

    def line(self, pts, width, c, mat="detail", id=None):
        if id is None:
            self.count += 1
            id = f"paint{self.count:05d}"
        pts = self.xy(pts, mat)
        run = []
        runs = []
        for a, b in zip(pts, pts[1:]):
            t0, t1 = (0.0, 1.0)
            valid = True
            dx = b[0] - a[0]
            dy = b[1] - a[1]
            for p, q in [(-dx, a[0]), (dx, 1 - a[0]), (-dy, a[1]), (dy, 1 - a[1])]:
                if abs(p) < 1e-12:
                    if q < 0:
                        valid = False
                        break
                elif p < 0:
                    t0 = max(t0, q / p)
                else:
                    t1 = min(t1, q / p)
            if not valid or t0 > t1:
                if run:
                    runs.append(run)
                    run = []
                continue
            aa = [min(1, max(0, a[j] + t0 * (b[j] - a[j]))) for j in (0, 1)]
            bb = [min(1, max(0, a[j] + t1 * (b[j] - a[j]))) for j in (0, 1)]
            if run and sum((abs(run[-1][j] - aa[j]) for j in (0, 1))) > 1e-06:
                runs.append(run)
                run = []
            if not run:
                run.append(aa)
            run.append(bb)
        if run:
            runs.append(run)
        for j, points in enumerate(runs):
            if (
                np.linalg.norm(np.diff(np.asarray(points), axis=0), axis=1).sum()
                < 1e-08
            ):
                continue
            self.add(
                "stroke",
                c,
                mat,
                id + "/" + str(j),
                points=points,
                width=width * self.camera[0],
            )

    def curve(self, pts, width, c, mat="detail", id=None):
        if len(pts) == 4:
            a, b, d, e = np.array(pts, float)
            pts = [
                (
                    (1 - u) ** 3 * a
                    + 3 * (1 - u) ** 2 * u * b
                    + 3 * (1 - u) * u * u * d
                    + u**3 * e
                ).tolist()
                for u in np.linspace(0, 1, 32)
            ]
        self.line(pts, width, c, mat, id)

    def star(self, x, y, r, c, n=5, mat="paint", id=None):
        self.poly(
            [
                [
                    x
                    + (r if i % 2 == 0 else r * 0.42)
                    * math.cos(-math.pi / 2 + i * math.pi / n),
                    y
                    + (r if i % 2 == 0 else r * 0.42)
                    * math.sin(-math.pi / 2 + i * math.pi / n),
                ]
                for i in range(n * 2)
            ],
            c,
            mat,
            id,
        )

    def text(
        self,
        txt,
        x,
        y,
        w,
        h,
        c="dark",
        font=None,
        *,
        readable=True,
        style_weight=None,
        screen_space=None,
    ):
        from .typography import emit_glyph, readability_core

        overlay = self.text_screen_space if screen_space is None else bool(screen_space)
        camera = self.camera
        if overlay:
            self.camera = (1, 0, 0)
        try:
            core = readability_core(h * self.size[1] / 562.5) if readable else 0.0
            for pts in glyph_contours(txt, font):
                emit_glyph(
                    self,
                    [[x + u * w, y + v * h] for u, v in pts],
                    c,
                    readable=readable,
                    style_weight=style_weight,
                    core=core,
                )
        finally:
            self.camera = camera

    def text_box(
        self,
        text,
        bounds,
        c="dark",
        *,
        id,
        font=None,
        align="left",
        valign="center",
        readable=True,
        style_weight=None,
        screen_space=None,
    ):
        from .authoring import text_box

        return text_box(
            self,
            text,
            bounds,
            c,
            id=id,
            font=font,
            align=align,
            valign=valign,
            readable=readable,
            style_weight=style_weight,
            screen_space=screen_space,
        )

    def logo(
        self,
        *,
        box=(775, 20, 205, 55),
        color="dark",
        style_weight=None,
        id="codeartist/logo",
    ):
        from .typography import CodeArtistLogo

        CodeArtistLogo(box=box, color=color, style_weight=style_weight, id=id).draw(
            self
        )

    def controls(self, **by_kind):
        from .authoring import controls

        return controls(self, **by_kind)

    def group(self, id, *, translate=(0, 0), rotate=0, scale=1, origin=(0, 0)):
        from .authoring import group

        return group(
            self, id, translate=translate, rotate=rotate, scale=scale, origin=origin
        )

    def object(self, category, object, material, part="body", appearance=None):
        from .semantic_appearance import object_scope

        return object_scope(self, category, object, material, part, appearance)

    def document(self):
        if hasattr(self, "_object_appearance_style"):
            import copy

            return copy.deepcopy(
                {
                    "schema": "artstyle.document.v1",
                    "size": list(self.size),
                    "operations": self.ops,
                    "semantic_style": self._object_appearance_style,
                    "object_appearance": self._object_appearance_plans,
                }
            )
        from .semantic_appearance import compile_tagged

        return {
            "schema": "artstyle.document.v1",
            "size": list(self.size),
            "operations": compile_tagged(
                self.ops, self.profile.get("semantic_appearances", {})
            ),
        }

    def use_object_appearance(self, style=None):
        from ..colors.object_appearance import use_object_appearance

        return use_object_appearance(self, style)

    def appearance_object(self, object_id, category, object, **kwargs):
        from ..colors.object_appearance import appearance_object

        return appearance_object(self, object_id, category, object, **kwargs)

    def decorate_surface(self, operation_id, decoration, quad):
        from ..colors.object_appearance import decorate_surface

        decorate_surface(self, operation_id, decoration, quad)
        return self

    def render(self):
        im = render_document(self.document(), self.style, seed=self.seed).image
        if hasattr(self, "focus_groups"):
            from .camera import rack_focus

            im = rack_focus(im, self.ops, self.focus_groups, self.focus_distance)
        return im


class EmbroideryModule:
    """A real optional directional satin-stitch stage, not noise or opacity."""

    def __init__(self, upgraded=False):
        self.upgraded = upgraded

    def petal(self, p, x, y, rx, ry, angle, c, id):
        outline = ellipse_points(x, y, rx, ry, angle, 40)
        p.poly(outline, c, "cloth", id + "/base")
        p.line(outline + [outline[0]], 0.8, "gold", id=id + "/outline")
        if not self.upgraded:
            return
        a = math.radians(angle)
        cs, sn = (math.cos(a), math.sin(a))
        for j, u in enumerate(np.linspace(-0.88, 0.88, 18)):
            if j / 17 > float(self.upgraded):
                continue
            half = ry * math.sqrt(max(0, 1 - u * u)) * 0.92
            xx = rx * u
            points = [
                [x + xx * cs - v * sn, y + xx * sn + v * cs]
                for v in [-half, -half * 0.2, half * 0.3, half]
            ]
            p.line(points, 0.65, "gold", id=id + f"/stitch/{j}")
            p.line(
                [[q[0] + 0.8, q[1] + 0.35] for q in points],
                0.45,
                c,
                id=id + f"/thread/{j}",
            )
        for j in range(0, 40, 2):
            if j / 38 <= float(self.upgraded):
                p.line(
                    [outline[j], outline[(j + 1) % 40]],
                    1.1,
                    "gold",
                    id=id + f"/seam/{j}",
                )
