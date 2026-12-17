"""Native deposition plus persistent optical state for the Lashley oil medium."""

import copy
import random

import numpy as np
from PIL import Image, ImageChops, ImageColor, ImageDraw, ImageFilter

from .backends import NativeBase
from ..core.contracts import seed_for
from ..core.geometry import ellipse_points, footprint
from ..media.region_support import control


class ReferenceOilBackend(NativeBase):
    def __init__(self, profile, size, seed):
        super().__init__(profile, size, seed)
        self.image = Image.new("RGB", size, self.style["ground"])
        self.halo = Image.new("L", size)
        self.cores = []
        self.scale = size[0] / 1100
        self.sid = profile["id"]

    def family(self, role):
        base = self.style["palette"][role]
        rgb = np.asarray(
            ImageColor.getrgb(base) if isinstance(base, str) else base, float
        )
        families = self.style["native_color_families"]
        if role in families:
            return families[role]
        from ..media._brush_physics import hsv_harmonize_family

        fam = hsv_harmonize_family(
            rgb,
            shadow_hue=275.0,
            hilite_hue=44.0,
            hue_pull=0.22,
            value_span=0.13,
            sat_shadow_boost=0.04,
            sat_hilite_shift=-0.04,
            hue_spread=9.0,
        )
        return ["#%02x%02x%02x" % tuple((int(round(v)) for v in row)) for row in fam]

    def apply(self, op):
        opts = copy.deepcopy(op.get("options", {}))
        opacity = control(opts, "opacity", 1, 0, 1)
        coverage = control(opts, "coverage", 1, 0, 8)
        illum = control(opts, "illumination", 1, 0, 2)
        angle = control(
            opts, "angle", -0.6, -100, 100
        )
        length = (
            control(opts, "length", 24, 0.1, 200)
            * self.scale
        )
        width = control(opts, "width", 8, 0.1, 200) * self.scale
        spacing = (
            control(opts, "spacing", 35, 0.1, 10000)
            * self.scale**2
        )
        if "luminous" in opts and (not isinstance(opts["luminous"], bool)):
            raise ValueError("luminous must be bool")
        if opacity == 0:
            return
        if self.sid == "lashley" and (
            opts.get("material") == "lettering" or "glyph_weight" in op
        ):
            self.paint_lettering(op, opacity)
            return
        rng = random.Random(seed_for(self.seed, op["id"]))
        role = self.pigment(op.get("pigment", "primary"))
        palette = self.family(role)
        if illum != 1:
            palette = [
                "#%02x%02x%02x"
                % tuple((min(255, round(c * illum)) for c in ImageColor.getrgb(rgb)))
                for rgb in palette
            ]
        material = opts.get("material", "paint")
        light_density = control(opts, "light_density", 0.7, 0, 1)
        family = opts.get("pigment_family")
        if family is not None:
            if family not in self.style["native_color_families"]:
                raise ValueError("Unknown native pigment family: " + str(family))
            palette = self.style["native_color_families"][family]
        if material == "sky":
            palette = self.style["native_color_families"][
                "sky" if self.sid == "lashley" else "light"
            ]
        local_style = {"palette": {"paint": palette}}
        pts = ellipse_points(op["box"]) if op["kind"] == "ellipse" else op["points"]
        if op["kind"] == "stroke":
            pts = footprint(
                pts, self.size, op.get("width", 2) * self.size[0] / 1000, [0.3, 1, 0.6]
            )
        small = material in ("detail", "lettering") or "glyph_weight" in op
        if small:
            length = min(length, 6 * self.scale)
            width = min(width, 3 * self.scale)
        before = self.image.copy() if opacity < 1 else None
        n = dict(
            points=pts,
            palette="paint",
            angle=angle,
            spacing=spacing / max(coverage, 0.0001),
        )
        n["size"] = [max(0.5, length * 0.4), length * 1.3]
        n["material"] = material
        n["role"] = role
        n["op_id"] = str(op.get("id", ""))
        if "appearance" in op:
            look = op["appearance"]
            n["surface"] = {
                "vegetation": "foliage_lights",
                "ground": "ground_snow",
                "water": "ground_snow",
                "sky": "sky",
            }.get(look["surface"], "architecture")
            if look.get("decorative_lights") is False and look["surface"] == "vegetation":
                n["surface"] = "architecture"
            n["highlight_strength"] = look["highlight_strength"]
            n["op_id"] = ""
            n["semantic_routed"] = True
        # A broad ivory metal panel competes with the light figure. Shift
        # only the body paint into reflected sky, before the specular pass.
        if (getattr(self, "painterly", False) and op["kind"] == "fill"
                and op.get("appearance", {}).get("surface") == "metal"
                and role in ("ivory_warm", "feather_cool")
                and not op["appearance"].get("emission")
                and op["appearance"].get("color_role") == "base"):
            local_style["palette"]["paint"] = (
                ["#404465", "#56597a", "#373955", "#65688e", "#464055"]
                if role == "ivory_warm" else
                ["#747fa5", "#918ca7", "#657496", "#9898ac"]
            )
        self.brush.shape(self.image, n, local_style, rng)
        xs_p = [x * self.size[0] for x, y in pts]
        ys_p = [y * self.size[1] for x, y in pts]
        bw_px = max(1.0, max(xs_p) - min(xs_p))
        bh_px = max(1.0, max(ys_p) - min(ys_p))
        minor_px = min(bw_px, bh_px)
        area_frac = bw_px * bh_px / max(1.0, float(self.size[0] * self.size[1]))
        # Local coverage is sufficient even on a large canvas. Quantise first
        # so the mask is identical at negative coordinates and clipped edges.
        lx, ly = max(0, int(min(xs_p))), max(0, int(min(ys_p)))
        rx = min(self.size[0], int(max(xs_p))+1)
        ry = min(self.size[1], int(max(ys_p))+1)
        if rx <= lx or ry <= ly:
            return
        mask = Image.new("L", (rx-lx,ry-ly))
        ImageDraw.Draw(mask).polygon([(int(x)-lx,int(y)-ly) for x,y in zip(xs_p,ys_p)],fill=255)
        if opacity >= 0.45:
            self.halo.paste(0, (lx, ly), mask if opacity==1 else mask.point(lambda a: int(a * opacity)))
        if material == "lit_foliage":
            yy, xx = np.nonzero(np.asarray(mask))
            yy += ly
            xx += lx
            if len(xx):
                foliage = self.style["native_color_families"]["tree"]
                deep_foliage = self.style["native_color_families"].get(
                    "evergreen", foliage[:3]
                )
                for _ in range(
                    int(len(xx) * 0.022 / max(0.01, self.scale**2) * coverage)
                ):
                    j = rng.randrange(len(xx))
                    x, y = (int(xx[j]), int(yy[j]))
                    self.brush.dab(
                        self.image,
                        x,
                        y,
                        rng.uniform(5, 16) * self.scale,
                        rng.choice(deep_foliage),
                        rng.uniform(-0.75, 0.75),
                        rng,
                    )
                for _ in range(
                    int(len(xx) * 0.028 / max(0.01, self.scale**2) * coverage)
                ):
                    j = rng.randrange(len(xx))
                    x, y = (int(xx[j]), int(yy[j]))
                    if rng.random() < 0.12:
                        continue
                    self.brush.dab(
                        self.image,
                        x,
                        y,
                        rng.uniform(4, 14) * self.scale,
                        rng.choice(foliage),
                        rng.choice([-0.38, 0.38]) + rng.uniform(-0.2, 0.2),
                        rng,
                    )
        low_id = str(op.get("id", "")).lower()
        non_emissive_id = any(
            (
                tok in low_id
                for tok in (
                    "steam",
                    "smoke",
                    "snow",
                    "key",
                    "cloud",
                    "bench",
                    "wall",
                    "floor",
                )
            )
        )
        auto_lum = (
            role in ("light", "light_core", "gold_light", "warm_amber")
            and (not small)
            and (not non_emissive_id)
            and (area_frac < 0.12)
        )
        luminous = material == "lit_foliage" or (
            opts["luminous"] if "luminous" in opts else auto_lum
        )
        if "appearance" in op:
            app = op["appearance"]
            surf = app.get("surface")
            is_lit_window = (
                surf == "architecture"
                and role in ("window", "gold_light", "light", "warm_amber", "light_core")
                and not small
                and area_frac < 0.04
            )
            is_warm_sparkle = (
                surf == "food"
                and role in ("gold_light", "lemon_glow", "warm_amber")
                and not small
                and area_frac < 0.0045
            )
            luminous = app["emission"] or is_lit_window or (is_warm_sparkle and app.get("material") == "keratin")
            # Only authored tree lights are allowed. Reflections use visible emitters.
            if not small and surf == "vegetation" and area_frac >= 0.002 and app.get("decorative_lights", False):
                xs_v, ys_v = np.nonzero(np.asarray(mask).T)
                xs_v += lx
                ys_v += ly
                if len(xs_v):
                    n_twinkle = max(1, min(6, int(len(xs_v) / max(320.0, 1100.0 * self.scale**2))))
                    hd = ImageDraw.Draw(self.halo)
                    warm_cols = self.style["native_color_families"].get("warm_amber", self.style["native_color_families"]["light"])
                    light_cols = self.style["native_color_families"]["light"]
                    for _ in range(n_twinkle):
                        idx = rng.randrange(len(xs_v))
                        tx, ty = int(xs_v[idx]), int(ys_v[idx])
                        tsize = rng.uniform(11.0, 22.0) * self.scale
                        ta = rng.uniform(-1.5, 1.5)
                        self.brush.dab(self.image, tx, ty, tsize * 1.35, rng.choice(warm_cols), ta, rng)
                        self.brush.dab(self.image, tx, ty, tsize * 0.85, rng.choice(light_cols), ta, rng)
                        rad = tsize * 0.95
                        hd.ellipse((tx - rad, ty - rad, tx + rad, ty + rad), fill=215)
                        self.cores.append((tx, ty, tsize * 0.88, ta, seed_for(self.seed, op["id"])))
        if luminous:
            xs, ys = np.nonzero(np.asarray(mask).T)
            xs += lx
            ys += ly
            is_veil = opacity < 0.36 and area_frac > 0.16
            if is_veil:
                count = (
                    max(1, int(len(xs) / (950 * self.scale**2) * coverage))
                    if len(xs) and coverage > 0
                    else 0
                )
            else:
                count = (
                    max(1, int(len(xs) / (185 * self.scale**2) * coverage))
                    if len(xs) and coverage > 0
                    else 0
                )
            if material == "lit_foliage":
                count = int(count * 1.75 * light_density)
            hd = ImageDraw.Draw(self.halo)
            max_lum_size = (
                min(15.0 * self.scale, max(3.2 * self.scale, minor_px * 0.62))
                if material != "lit_foliage"
                else 15.5 * self.scale
            )
            if is_veil:
                max_lum_size = 4.5 * self.scale
            min_lum_size = max(2.0 * self.scale, max_lum_size * 0.42)
            warm_halo_cols = self.style["native_color_families"].get(
                "warm_amber", self.style["native_color_families"]["light"]
            )
            for _ in range(count):
                i = rng.randrange(len(xs))
                x, y = (int(xs[i]), int(ys[i]))
                size = rng.uniform(min_lum_size, max_lum_size)
                a = rng.uniform(-2, 2)
                if not is_veil and size >= 6 * self.scale and (rng.random() < 0.55):
                    self.brush.dab(
                        self.image,
                        x,
                        y,
                        size * 1.22,
                        rng.choice(warm_halo_cols),
                        a,
                        rng,
                    )
                color = rng.choice(
                    self.style["native_color_families"]["snow" if is_veil else "light"]
                )
                self.brush.dab(self.image, x, y, size, color, a, rng)
                if not is_veil:
                    radius = size * 0.90
                    hd.ellipse(
                        (x - radius, y - radius, x + radius, y + radius),
                        fill=round(240 * opacity),
                    )
                    if rng.random() < self.style["glow"]["core_fraction"]:
                        self.cores.append(
                            (x, y, size, a, seed_for(self.seed, op["id"]))
                        )
        if before is not None:
            self.image = Image.blend(before, self.image, opacity)

    def paint_lettering(self, op, opacity):
        """Native pigment inside font contours, with independent soft light bloom."""
        from ..scene.typography import _mask

        box, mask = _mask(tuple(map(tuple, op["points"])), self.size, False)
        palette = self.family(self.pigment(op.get("pigment", "primary")))
        rng = random.Random(seed_for(self.seed, op["id"]))
        base = tuple(
            np.mean([ImageColor.getrgb(c) for c in palette], axis=0).astype(int)
        )
        paint = Image.new("RGB", mask.size, base)
        pixels = np.asarray(mask)
        yy, xx = np.nonzero(pixels > 100)
        for _ in range(max(1, int(len(xx) / max(1, 8 * self.scale * self.scale)))):
            if not len(xx):
                break
            j = rng.randrange(len(xx))
            self.brush.dab(
                paint,
                int(xx[j]),
                int(yy[j]),
                rng.uniform(2, 7) * self.scale,
                rng.choice(palette),
                rng.uniform(-0.9, -0.3),
                rng,
            )
        alpha = mask.point(lambda a: round(a * opacity))
        self.image.paste(paint, box[:2], alpha)
        glow = control(op.get("options", {}), "lettering_glow", 0.3, 0, 1)
        if sum(base) / 3 > 175 and glow:
            bloom = mask.point(
                lambda a: round(a * glow * opacity * op.get("glyph_weight", 1))
            )
            old = self.halo.crop(box)
            self.halo.paste(ImageChops.lighter(old, bloom), box[:2])

    def snapshot(self):
        a = np.asarray(self.image, dtype=float).copy()
        from ..media._brush_physics import apply_impasto_lighting

        h_buf = getattr(self.image, "_lashley_height", None)
        w, h = self.size
        yy, xx = np.mgrid[:h, :w].astype(np.float32)
        linen = (
            np.sin(xx * 2.1 + 0.3 * np.sin(yy * 0.07)) * 0.45
            + np.sin(yy * 2.0 + 0.3 * np.cos(xx * 0.07)) * 0.45
        ) * 0.055
        total_h = (
            h_buf + linen * np.clip(1 - h_buf * 0.45, 0.2, 1)
            if h_buf is not None
            else linen
        )
        a = apply_impasto_lighting(
            a,
            total_h,
            light_dir=(-0.42, -0.7, 0.58),
            relief_scale=2.35,
            ambient_diffuse=0.26,
            specular_strength=0.16,
            specular_shininess=22.0,
            warm_light=(255.0, 245.0, 224.0),
        ).astype(float)
        cfg = self.style["glow"]
        # Compress the diffuse halo where many luminous marks overlap.
        # The final specular touches remain independent of this exposure.
        for radius, gain in cfg["layers"]:
            field = (
                np.asarray(
                    self.halo.filter(ImageFilter.GaussianBlur(radius * self.scale)),
                    float,
                )
                * gain
            )
            if getattr(self, "painterly", False):
                field *= 1.0 - 0.42 * np.clip(field / max(1, 200 * gain), 0, 1)
            a += field[:, :, None] * np.array(cfg["tint"])
        lum_a = (a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114) / 255.0
        sh_lift = np.clip((0.24 - lum_a) / 0.24, 0.0, 1.0) ** 1.4
        a = a + sh_lift[..., None] * np.array([20.0, 18.0, 32.0])
        result = Image.fromarray(a.clip(0, 255).astype("uint8"))
        for x, y, size, angle, seed in self.cores:
            if self.halo.getpixel((x, y)) == 0:
                continue
            rng = random.Random(seed + int(x) * 1337 + int(y))
            self.brush.dab(
                result,
                x,
                y,
                size * 0.62,
                rng.choice(self.style["native_color_families"]["light_core"]),
                angle,
                rng,
            )
        core_h = getattr(result, "_lashley_height", None)
        if core_h is not None:
            lit_cores = apply_impasto_lighting(
                np.asarray(result, np.float32),
                core_h,
                light_dir=(-0.42, -0.7, 0.58),
                relief_scale=2.5,
                ambient_diffuse=0.22,
                specular_strength=0.22,
                specular_shininess=26.0,
                warm_light=(255.0, 252.0, 238.0),
            )
            return Image.fromarray(np.uint8(np.clip(lit_cores, 0, 255)))
        return result
    def inspect_state(self):
        return {
            "state_model": "ordered_canvas_with_native_light",
            "emissive_cores": len(self.cores),
            "lighting": self.sid,
        }
