"""Adapters for migrated, engine-owned painters, retaining native contours and details.

The document API uses normalized geometry; the native API preserves each painter's
original coordinate contract for lossless replay of existing authored scenes.
"""

import copy
import importlib
import math
import random

import numpy as np
from PIL import Image, ImageColor, ImageDraw

from ..core.contracts import check
from ..core.geometry import ellipse_points


class MigratedNativeBackend:
    def __init__(self, profile, size, seed):
        self.profile = copy.deepcopy(profile)
        self.size = tuple(size)
        self.seed = seed
        self.sid = profile["implementation"]
        self.style = copy.deepcopy(profile["native_style"])
        prefix = "artstyle.media." + self.sid
        self.painter = importlib.import_module(prefix + ".paint")
        self.rng = np.random.default_rng(seed)
        self.random = random.Random(seed)
        self.native = None
        self._saitou_lights = []
        if profile["native_interface"] == "canvas":
            self.native = self.painter.Canvas(size, seed=seed)
            self.native.style = copy.deepcopy(self.style)
            if self.sid == "garo":
                self.native.colors = self.native.style["palette"]
            else:
                self.native.palette = self.native.style["palette"]
        else:
            self.brush = importlib.import_module(prefix + ".brush")
            color = self.style["palette"][profile["aliases"]["paper"]]
            if isinstance(color, list) and isinstance(color[0], str):
                color = color[0]
            self.image = Image.new(
                "RGB", size, color if isinstance(color, str) else tuple(color)
            )
        if "_color_model" in profile:
            self.image = Image.new("RGB", size, self.rgb("paper"))

    @property
    def image(self):
        return self.native.image if self.native is not None else self._image

    @image.setter
    def image(self, value):
        if self.native is not None:
            self.native.image = value
        else:
            self._image = value

    def rgb(self, name):
        value = self.style["palette"][self.pigment(name)]
        if isinstance(value, list) and value and isinstance(value[0], str):
            value = value[0]
        return ImageColor.getrgb(value) if isinstance(value, str) else tuple(value)

    def pigment(self, value):
        role = self.profile["aliases"].get(value, value)
        check(role in self.style["palette"], "Unknown native pigment: " + str(value))
        return role

    def _apply_saitou(self, op, kind, role, xy, box, opts, wi, scale):
        w, h = self.size
        brush = opts.pop("brush", None)
        is_glyph = "glyph_weight" in op or str(op.get("id", "")).startswith(
            ("codeartist/logo", "workflow/logo")
        )
        if kind == "stroke":
            self.native.stroke(xy, role, wi, **opts)
            return
        mask = self.native.mask(ellipse=box) if box else self.native.mask(points=xy)
        xs = [p[0] for p in xy]
        ys = [p[1] for p in xy]
        bx = box if box else (min(xs), min(ys), max(xs), max(ys))
        bw = max(1.0, bx[2] - bx[0])
        bh = max(1.0, bx[3] - bx[1])
        cx, cy = ((bx[0] + bx[2]) * 0.5, (bx[1] + bx[3]) * 0.5)
        minor = min(bw, bh)
        low_id = str(op.get("id", "")).lower()
        if brush == "halo":
            check(box is not None, "Halo requires ellipse geometry")
            self._saitou_lights.append((cx, cy))
            self.native.halo(box)
            return
        if brush == "lit_grass":
            light = opts.pop("light", None)
            check(
                isinstance(light, (list, tuple)) and len(light) == 2,
                "lit_grass requires normalized light position",
            )
            self.native.lit_grass(
                mask,
                (light[0] * w, light[1] * h),
                radius=opts.pop("radius", 650) * scale,
            )
            check(not opts, "Unused lit_grass options: " + str(opts))
            return
        if brush == "glints":
            self.native.glints(mask, opts.pop("count", 800))
            check(not opts, "Unused glint options")
            return
        if brush == "oil_marks":
            colors = [self.pigment(c) for c in opts.pop("colors", [role])]
            self.native.oil_marks(
                mask,
                colors,
                opts.pop("count", 1000),
                length=tuple((v * scale for v in opts.pop("length", [8, 30]))),
                width=tuple((v * scale for v in opts.pop("breadth", [2, 6]))),
                angle=opts.pop("angle", 0),
                spread=opts.pop("spread", 0.15),
            )
            check(not opts, "Unused oil mark options")
            return
        check(brush in (None, "pigment"), "Unknown Saitou brush: " + str(brush))
        if "soft" in opts:
            if opts["soft"] is True:
                opts["soft"] = max(10.0 * scale, minor * 0.34)
            elif opts["soft"] is False:
                opts["soft"] = 0.0
            else:
                opts["soft"] = float(opts["soft"]) * scale
        look = op.get("appearance")
        if look is not None:
            self.native.pigment(mask, role, **opts)
            if look["surface"] == "sky" and bw >= w * 0.65 and (bh >= h * 0.15):
                self.native.night_sky(mask)
            elif look["emission"]:
                self.native.soft_halo(bx, strength=0.35)
            return
        if brush is None and (not is_glyph):
            opacity = float(opts.get("opacity", 1.0))
            area_frac = bw * bh / float(w * h)
            if (
                role in ("sky", "water")
                and area_frac > 0.32
                and (bx[1] <= h * 0.08)
                and (bw >= w * 0.75)
            ):
                self.native.pigment(mask, role, **opts)
                self.native.night_sky(mask)
                return
            is_glow_id = ("glow" in low_id or "halo" in low_id) and "cut" not in low_id
            is_sky_orb = (
                role == "sky_light"
                and 0.65 <= bw / bh <= 1.55
                and (bw < w * 0.45)
                and (opacity >= 0.5)
            )
            if is_glow_id or is_sky_orb:
                if role in ("yellow", "core"):
                    self.native.soft_halo(bx, strength=min(0.85, opacity * 1.1))
                else:
                    glow_opts = dict(opts)
                    glow_opts["soft"] = max(glow_opts.get("soft", 0.0), minor * 0.38)
                    glow_opts["opacity"] = min(opacity, 0.36 if is_sky_orb else opacity)
                    self.native.pigment(mask, role, **glow_opts)
                return
            if role in ("yellow", "core", "star") and opacity >= 0.65:
                is_star = "star" in low_id or (
                    len(xy) in (10, 11, 12) and minor <= 55 * scale
                )
                is_moon_or_lamp = (
                    role in ("yellow", "core")
                    and 0.6 <= bw / bh <= 1.65
                    and (12 * scale <= minor <= w * 0.36)
                    and ("cut" not in low_id)
                    and ("board" not in low_id)
                )
                if is_moon_or_lamp:
                    self._saitou_lights.append((cx, cy))
                    self.native.soft_halo(
                        bx, strength=0.72 if minor >= 36 * scale else 0.45
                    )
                    p_opts = dict(opts)
                    p_opts.setdefault("soft", max(1.2 * scale, minor * 0.04))
                    p_opts.setdefault("rough", 0.14)
                    self.native.pigment(mask, role, **p_opts)
                    cnt = max(25, min(650, int(bw * bh / (6.5 * scale * scale))))
                    self.native.oil_marks(
                        mask,
                        ["yellow", "core", (234, 222, 108)],
                        cnt,
                        (3.5 * scale, 12 * scale),
                        (1.2 * scale, 3.5 * scale),
                        -0.3,
                        0.75,
                        (35, 95),
                    )
                    return
                if is_star:
                    if minor >= 8 * scale:
                        self.native.soft_halo(
                            (
                                cx - minor * 0.9,
                                cy - minor * 0.9,
                                cx + minor * 0.9,
                                cy + minor * 0.9,
                            ),
                            strength=0.38,
                        )
                    p_opts = dict(opts)
                    p_opts.setdefault("soft", 0.6 * scale)
                    p_opts.setdefault("rough", 0.12)
                    self.native.pigment(mask, role, **p_opts)
                    if cy < h * 0.52 and minor <= 18 * scale:
                        self.native.cross_star(cx, cy, max(4.0 * scale, minor * 0.85))
                    return
            if role == "hill" and bw >= w * 0.45 and (bh >= 24 * scale):
                self.native.pigment(mask, role, **opts)
                cnt = max(120, min(1800, int(bw * bh / (32.0 * scale * scale))))
                self.native.oil_marks(
                    mask,
                    ["hill", (29, 58, 56), (46, 78, 72)],
                    cnt,
                    (6 * scale, 18 * scale),
                    (1.2 * scale, 3.0 * scale),
                    -0.15,
                    0.35,
                    (28, 72),
                )
                return
            if role == "grass" and bw >= w * 0.45 and (bh >= 20 * scale):
                self.native.pigment(mask, role, **opts)
                light_px = (
                    self._saitou_lights[0]
                    if self._saitou_lights
                    else (w * 0.65, h * 0.25)
                )
                self.native.lit_grass(mask, light_px, radius=620 * scale)
                return
            if (
                role in ("wood", "coat", "skin")
                and minor >= 9 * scale
                and (opacity >= 0.6)
            ):
                self.native.pigment(mask, role, **opts)
                base_rgb = np.asarray(self.native.palette[role], dtype=int)
                tints = [
                    tuple(np.clip(base_rgb + d, 0, 255).tolist())
                    for d in ([-10, -9, -8], [9, 9, 7], [4, 6, 3])
                ]
                ang = 0.05 if bw >= bh * 1.3 else -1.52
                cnt = max(12, min(550, int(bw * bh / (26.0 * scale * scale))))
                self.native.oil_marks(
                    mask,
                    tints,
                    cnt,
                    (3.5 * scale, min(14 * scale, max(5 * scale, minor * 0.45))),
                    (1.0, max(2.0, 2.2 * scale)),
                    ang,
                    0.22,
                    (28, 75),
                )
                return
        self.native.pigment(mask, role, **opts)

    def apply(self, op):
        kind = op["kind"]
        opts = copy.deepcopy(op.get("options", {}))
        w, h = self.size
        role = self.pigment(op.get("pigment", "primary"))
        scale = w / 1000.0
        wi = max(1, round(op.get("width", 3) * scale))
        if kind == "lettering":
            check(self.sid == "garo", "Native lettering unavailable")
            at = (op["at"][0] * w, op["at"][1] * h)
            size = max(1, round(op.get("font_size", 30) * scale))
            outline = round(opts.get("outline", 0) * scale)
            if opts.get("japanese", True):
                self.native.japanese(
                    op["text"],
                    at,
                    size,
                    role,
                    outline,
                    vertical=op.get("vertical", False),
                    distort=opts.get("distort", 1),
                    font_path=op["font_path"],
                )
            else:
                check(
                    not op.get("vertical", False),
                    "Latin vertical lettering is not supported",
                )
                self.native.lettering(
                    op["text"],
                    at,
                    size,
                    role,
                    outline,
                    tilt=opts.get("tilt", 4),
                    font_path=op["font_path"],
                )
            return
        points = ellipse_points(op["box"]) if kind == "ellipse" else op["points"]
        xy = [(x * w, y * h) for x, y in points]
        box = (
            tuple((v * (w if i % 2 == 0 else h) for i, v in enumerate(op["box"])))
            if kind == "ellipse"
            else None
        )
        if self.sid == "garo":
            if kind == "stroke":
                self.native.line(xy, role, wi)
            elif kind == "ellipse":
                self.native.oval(
                    box, role, max(1, round(opts.get("outline_width", 4) * scale))
                )
            else:
                self.native.shape(
                    xy,
                    role,
                    max(
                        1,
                        round(
                            opts.get("outline_width", self.style["outline_width"])
                            * scale
                        ),
                    ),
                )
        elif self.sid == "saitou":
            self._apply_saitou(op, kind, role, xy, box, opts, wi, scale)
        else:
            # The restored native brush owns its paint opacity; document alpha
            # controls the complete operation, including its opaque underpaint.
            alpha = opts.pop("alpha", 255) / 255
            if alpha == 0:
                return
            before = self.image.copy() if alpha < 1 else None
            look = op.get('appearance', {})
            extent = np.ptp(np.asarray(points),axis=0)
            if look.get('surface') == 'sky' and kind != 'stroke' and extent[0] >= .55 and extent[1] >= .08:
                from ..media.kurtis.surfaces import sky
                from ..core.contracts import seed_for
                sky(self.image, points, self.style, seed_for(self.seed,'kurtis/sky'), look.get('sky_light'))
                if before is not None:self.image = Image.blend(before,self.image,alpha)
                return
            if look and kind != 'stroke':
                opts['palette_contrast'] = .75 if look.get('surface') == 'character' else .95
            colors = opts.pop("colors", self.style["palette"][role])
            if isinstance(colors, str):
                colors = [colors]
            elif len(colors) == 3 and all(
                (isinstance(v, (int, float)) for v in colors)
            ):
                colors = ["#%02x%02x%02x" % tuple((round(v) for v in colors))]
            if look and 'glyph_weight' not in op and not look.get('emission'):
                from ..media.kurtis.surfaces import aerial_palette
                colors = aerial_palette(colors, look, self.style)
            if kind == "stroke":
                stroke_base = self.image.copy()
                stroke_mask = Image.new('L', self.image.size)
                ImageDraw.Draw(stroke_mask).line(xy, fill=255, width=wi, joint='curve')
                stroke_colour = tuple(np.rint(np.mean([ImageColor.getrgb(c) for c in colors],axis=0)).astype(int))
                ImageDraw.Draw(self.image).line(xy, fill=stroke_colour, width=wi, joint='curve')
                brush = opts.pop("brush", "wave")
                check(brush in ["wave", "oil"], "Unknown Kurtis stroke brush")
                for a, b in zip(xy, xy[1:]):
                    length = float(np.linalg.norm(np.array(b) - a))
                    if length < 0.5:
                        continue
                    cx = (a[0] + b[0]) / 2.0
                    cy = (a[1] + b[1]) / 2.0
                    angle = float(np.arctan2(b[1] - a[1], b[0] - a[0]))
                    if brush == "wave" and abs(angle) < 0.24:
                        self.brush.broken_wave(
                            self.image,
                            cx,
                            cy,
                            length,
                            wi,
                            self.random.choice(colors),
                            self.random,
                            opts.get("alpha", 210),
                        )
                    else:
                        step = max(2.5, min(11.0 * scale, wi * 1.35))
                        steps = max(1, int(math.ceil(length / step)))
                        dab_len = min(length, max(wi * 1.6, step * 1.75))
                        for s_i in range(steps):
                            u = (s_i + 0.5) / steps
                            px = a[0] + (b[0] - a[0]) * u
                            py = a[1] + (b[1] - a[1]) * u
                            self.brush.oil_dab(
                                self.image,
                                px,
                                py,
                                dab_len,
                                max(1.4, wi * 1.05),
                                self.random.choice(colors),
                                angle,
                                self.random,
                            )
                if brush == "oil":
                    stroke_base.paste(self.image, (0,0), stroke_mask)
                    self.image = stroke_base
            elif "glyph_weight" in op or str(op.get("id", "")).startswith(
                ("codeartist/logo", "workflow/logo")
            ):
                self.brush.painted_shape(
                    self.image,
                    dict(
                        points=points, colors=colors, **{**opts, "stroke_scale": 0.35}
                    ),
                    self.random,
                )
            else:
                self.brush.painted_shape(
                    self.image, dict(points=points, colors=colors, **opts), self.random
                )
            water_marks = op.get("appearance", {}).get("water_marks")
            if water_marks and kind != "stroke":
                from ..media.kurtis.water import paint_water
                from ..core.contracts import seed_for
                paint_water(self.image, points, self.style, dict(water_marks,light_x=look.get('light_x'),lights=look.get('reflected_lights',[])), seed_for(self.seed, op["id"] + "/water"))
            if look.get('emission') and kind != 'stroke':
                from ..media.kurtis.surfaces import light
                light(self.image, points, colors)
            if before is not None:
                self.image = Image.blend(before, self.image, alpha)


    def snapshot(self):
        if self.native is not None:
            c = copy.deepcopy(self.native)
            if self.sid == "garo":
                c.finish()
            else:
                c.scumble()
            return c.image.copy()
        return self.image.copy()

    def inspect_state(self):
        return {
            "state_model": "ordered_native_canvas",
            "implementation": self.sid,
            "engine_owned": True,
            "native_version": self.style["version"],
        }


def open_native_canvas(style, *, size, seed=41):
    """Return the engine-owned native Canvas (pixel coordinates, explicit finishing)."""
    from ..api import open_surface

    surface = open_surface(style, size=tuple(size), seed=seed)
    check(
        surface.descriptor.get("native_interface") == "canvas",
        "Style has no native Canvas interface",
    )
    return surface.backend.native


def render_native_scene(scene, style, *, size=None, seed=None):
    """Replay a native data-only scene using engine-owned media and settings."""
    from ..api import RenderResult, describe

    d = describe(style)
    check(d.get("native_interface") == "scene", "Style has no native scene renderer")
    module = importlib.import_module("artstyle.media." + d["implementation"] + ".paint")
    if style == "kurtis":
        data = copy.deepcopy(scene)
        if size:
            data["size"] = list(size)
        im = module.render(
            data,
            style=copy.deepcopy(d["native_style"]),
            seed=62 if seed is None else seed,
        )
    else:
        raise ValueError("Unsupported native scene implementation")
    return RenderResult(
        im,
        [{"kind": "native_scene", "schema": scene.get("schema", "kurtis.seascape.v1")}],
        {"engine_owned": True, "implementation": style},
        d,
    )
