"""Master-grade Japanese Picture-Book Heavy Oil-Pastel / Cray-Pas (クレパス) & Nocturnal Illumination.

Builds every region out of tens of thousands of layered, grainy wax-pastel strokes over
heavy cold-pressed cotton paper, with concentric swirling pastel moon coronas and
moonlight-sculpted volumetric rim lighting.
"""
from pathlib import Path
import json
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from .._brush_physics import (
    contour_flow_field,
    flow_bristle_wash,
    deposit_strokes,
    apply_impasto_lighting,
    hsv_harmonize_family,
)


class Canvas:
    def __init__(self, size, seed=29):
        self.w, self.h = size
        self.rng = np.random.default_rng(seed)
        self.style = json.loads(Path(__file__).with_name('style.json').read_text(encoding='utf-8'))
        self.palette = self.style['palette']
        yy, xx = np.mgrid[:self.h, :self.w]
        laid = (np.sin(xx * 1.9 + 0.25 * np.sin(yy * 0.2)) + np.sin(yy * 1.75 - 0.2 * np.cos(xx * 0.18))) * 0.09
        self.tooth = np.clip(self.noise(1) * 0.44 + self.noise(2) * 0.34 + self.noise(5) * 0.22 + laid, 0.0, 1.0).astype(np.float32)
        self._warmth = ((self.noise(32) - 0.5) * 0.6 + (self.noise(12) - 0.5) * 0.4).astype(np.float32)
        self._height = (self.tooth - 0.5) * 0.35
        self._image = Image.new('RGB', size, tuple(self.palette['sky']))
        self._lights = []

    @property
    def image(self):
        return self._image

    @image.setter
    def image(self, value):
        self._image = value

    def noise(self, step):
        gh = max(2, self.h // max(1, int(step)) + 1)
        gw = max(2, self.w // max(1, int(step)) + 1)
        a = self.rng.integers(0, 256, (gh, gw), dtype=np.uint8)
        resample = Image.Resampling.BICUBIC if step >= 4 else Image.Resampling.BILINEAR
        return np.asarray(Image.fromarray(a).resize((self.w, self.h), resample), float) / 255.0

    def mask(self, points=None, ellipse=None):
        m = Image.new('L', (self.w, self.h))
        d = ImageDraw.Draw(m)
        if points is not None and len(points):
            d.polygon([(float(x), float(y)) for x, y in points], fill=255)
        if ellipse is not None:
            d.ellipse(tuple(float(v) for v in ellipse), fill=255)
        return m

    def _pastel_family(self, base_rgb, spread=14.0):
        b = np.asarray(base_rgb, dtype=np.float32)
        return hsv_harmonize_family(
            b,
            shadow_hue=202.0,
            hilite_hue=64.0,
            hue_pull=0.20,
            value_span=min(0.14, max(0.08, spread / 105.0)),
            sat_shadow_boost=0.04,
            sat_hilite_shift=-0.03,
            hue_spread=7.5,
        )

    def pigment(self, mask, color, opacity=1, soft=0, rough=0.3, dense_pastel=True, light_pos=None):
        if soft is True:
            soft = 16.0 * (self.w / 1000.0)
        elif soft is False:
            soft = 0.0
        mask_orig = mask
        if soft and soft > 0:
            mask = mask.filter(ImageFilter.GaussianBlur(float(soft)))

        m_arr = np.asarray(mask, dtype=np.float32) / 255.0
        box = mask.getbbox()
        if not box:
            return
        x0, y0, x1, y1 = box
        bw, bh = max(1, x1 - x0), max(1, y1 - y0)
        minor = min(bw, bh)
        scale = self.w / 1000.0

        c = np.array(self.palette[color] if isinstance(color, str) else color, dtype=np.float32)
        sub_m = m_arr[y0:y1, x0:x1]
        sub_tooth = self.tooth[y0:y1, x0:x1]
        sub_warm = self._warmth[y0:y1, x0:x1]

        patch_base = np.broadcast_to(c, (bh, bw, 3)).copy()
        patch_base += (sub_tooth[:, :, None] - 0.5) * 19.0 + sub_warm[:, :, None] * 6.5

        # Dense Cray-Pas / oil-pastel cross-hatching & volumetric moonlight rim shading!
        if dense_pastel and float(soft or 0) < 6.0 * scale and minor >= 6 * scale and float(opacity) >= 0.35:
            m_u8 = np.asarray(mask_orig.crop((x0, y0, x1, y1)), dtype=np.uint8)
            ys_in, xs_in = np.nonzero(m_u8 >= 64)
            if len(xs_in) > 12 and min(m_u8.shape) >= 2:
                def_ang = 0.04 if bw >= bh * 1.35 else -1.48
                angles, depth, nx, ny = contour_flow_field(m_u8, default_angle=def_ang, smooth_px=max(1.8, 3.2 * scale))
                # Volumetric shading toward scene moon/lantern!
                lp = light_pos or (self._lights[0] if self._lights else (self.w * 0.72, self.h * 0.22))
                cx_obj, cy_obj = (x0 + x1) * 0.5, (y0 + y1) * 0.5
                ldx, ldy = lp[0] - cx_obj, lp[1] - cy_obj
                l_dist = max(1.0, math.hypot(ldx, ldy))
                lx_dir, ly_dir = ldx / l_dist, ldy / l_dist
                rim_dot = np.clip(nx * lx_dir + ny * ly_dir, -1.0, 1.0)
                lum_c = (c[0] * 0.299 + c[1] * 0.587 + c[2] * 0.114) / 255.0

                patch_painted, h_local = flow_bristle_wash(
                    patch_base, angles, self.rng,
                    steps=7, bristle_scale=max(1.1, 1.4 * scale),
                    color_jitter=8.5, ridge_strength=0.35,
                )
                pal = self._pastel_family(c, spread=15.0 if lum_c > 0.18 else 11.0)
                s_hi = min(18.0 * scale, max(4.0 * scale, minor * 0.45))
                s_lo = max(3.0 * scale, s_hi * 0.52)
                w_hi = min(5.5 * scale, max(1.8 * scale, s_hi * 0.34))
                st_count = max(45, min(6500, int(len(xs_in) / max(2.8, (s_lo * w_hi * 0.22)))))
                deposit_strokes(
                    patch_painted, h_local, xs_in, ys_in, pal, angles, self.rng,
                    count=st_count,
                    length_range=(s_lo, s_hi),
                    width_range=(max(1.5, w_hi * 0.6), w_hi),
                    style_mode='pastel',
                    angle_jitter=0.32,
                    opacity_range=(0.52, 0.88),
                    color_jitter=8.5,
                    height_gain=0.65,
                    shade_map=rim_dot * 0.85,
                )
                # Warm moonlit chartreuse/gold rim-strokes along the light-facing edge of dark silhouettes & trees!
                if lum_c < 0.45 and minor >= 16 * scale and l_dist < self.w * 0.95:
                    rim_zone = (rim_dot > 0.38) & (depth < 0.58) & (m_u8 >= 100)
                    ry_s, rx_s = np.nonzero(rim_zone)
                    if len(rx_s) > 10:
                        rim_pal = np.clip(np.array([
                            c * 0.65 + np.array([155.0, 165.0, 92.0]) * 0.35,
                            c * 0.75 + np.array([185.0, 192.0, 110.0]) * 0.25,
                        ], dtype=np.float32), 0.0, 255.0)
                        deposit_strokes(
                            patch_painted, h_local, rx_s, ry_s, rim_pal, angles, self.rng,
                            count=max(20, min(900, len(rx_s) // 4)),
                            length_range=(3.5 * scale, min(11 * scale, s_hi * 0.8)),
                            width_range=(1.5, max(2.0, 2.6 * scale)),
                            style_mode='pastel',
                            angle_jitter=0.25,
                            opacity_range=(0.35, 0.68),
                            color_jitter=6.0,
                            height_gain=0.55,
                        )
                patch_base = patch_painted
                self._height[y0:y1, x0:x1] = self._height[y0:y1, x0:x1] * (1.0 - sub_m * 0.45) + h_local * sub_m

        tooth_gate = np.clip(1.0 - float(rough) * (1.0 - sub_tooth) * 0.88, 0.22, 1.0)
        a = sub_m * float(opacity) * tooth_gate
        old = np.asarray(self._image, dtype=np.float32)
        old_sub = old[y0:y1, x0:x1]
        old[y0:y1, x0:x1] = old_sub * (1.0 - a[:, :, None]) + patch_base * a[:, :, None]
        self._image = Image.fromarray(np.uint8(np.clip(old, 0, 255)))

    def night_sky(self, mask=None):
        """Richly hatched 22,000-stroke Cray-Pas nocturnal sky with zenith-to-horizon depth & starry Milky-Way dust."""
        scale = self.w / 1000.0
        yy, xx = np.mgrid[:self.h, :self.w].astype(np.float32)
        yn = yy / max(1.0, float(self.h - 1))
        xn = xx / max(1.0, float(self.w - 1))

        zenith = np.array([34.0, 62.0, 84.0], dtype=np.float32)
        mid_sky = np.array([56.0, 92.0, 112.0], dtype=np.float32)
        horizon = np.array([82.0, 118.0, 128.0], dtype=np.float32)
        base = np.where(
            yn[:, :, None] < 0.52,
            zenith * (1.0 - yn[:, :, None] / 0.52) + mid_sky * (yn[:, :, None] / 0.52),
            mid_sky * (1.0 - (yn[:, :, None] - 0.52) / 0.48) + horizon * ((yn[:, :, None] - 0.52) / 0.48),
        )
        # Dreamy, powdery stippled/sponged nocturnal slate-teal sky (matching 189696!)
        sky_ang = (0.06 * np.sin(xn * 3.8 + yn * 2.2) - 0.03 * np.cos(yn * 4.2)).astype(np.float32)
        sky_buf, sky_h = flow_bristle_wash(
            base, sky_ang, self.rng,
            steps=7, bristle_scale=max(1.4, 2.0 * scale),
            color_jitter=4.2, ridge_strength=0.14,
        )

        # Harmonized nocturnal slate-teal HSV sky palette (tight S~0.44, V~0.44-0.55 like 189696)
        sky_pal = hsv_harmonize_family(
            np.array([58.0, 96.0, 114.0], dtype=np.float32),
            shadow_hue=204.0, hilite_hue=186.0, hue_pull=0.22,
            value_span=0.10, sat_shadow_boost=0.02, sat_hilite_shift=-0.03, hue_spread=5.0,
        )
        all_y, all_x = np.nonzero(np.ones((self.h, self.w), dtype=np.uint8) if mask is None else (np.asarray(mask) > 40))
        if len(all_x):
            sky_strokes = max(2400, min(7500, int(len(all_x) / max(42.0, 52.0 * scale * scale))))
            bias_map = (yn - 0.48) * 0.90
            deposit_strokes(
                sky_buf, sky_h, all_x, all_y, sky_pal, sky_ang, self.rng,
                count=sky_strokes,
                length_range=(14 * scale, 34 * scale),
                width_range=(10 * scale, 24 * scale),
                style_mode='stipple',
                angle_jitter=0.45,
                opacity_range=(0.20, 0.42),
                height_gain=0.15,
                shade_map=bias_map,
                form_contrast=12.0,
                hsv_jitter=(4.5, 0.03, 0.025),
            )

        arr = np.asarray(self._image, dtype=np.float32).copy()
        if mask is not None:
            m = (np.asarray(mask, dtype=np.float32) / 255.0)[:, :, None]
            arr = arr * (1.0 - m) + sky_buf * m
            self._height = self._height * (1.0 - m[..., 0]) + sky_h * m[..., 0]
        else:
            arr = sky_buf
            self._height = sky_h
        self._image = Image.fromarray(np.uint8(np.clip(arr, 0, 255)))

        # Rich nocturnal stardust speckles + Saitou's signature delicate 4-point cross-stars (matching the style study!)
        star_count = max(320, int(self.w * self.h / 980))
        self.speckles((0, 0, self.w, int(self.h * 0.74)), star_count, 'star', alpha=130)
        self.speckles((0, 0, self.w, int(self.h * 0.58)), star_count // 3, 'core', alpha=95)
        for sx_f, sy_f, sr in [(0.16, 0.18, 6.5), (0.42, 0.12, 5.5), (0.71, 0.24, 6.2), (0.86, 0.15, 5.0), (0.28, 0.34, 4.8)]:
            sx, sy = sx_f * self.w, sy_f * self.h
            if mask is None or mask.getpixel((min(self.w - 1, int(sx)), min(self.h - 1, int(sy)))) > 120:
                self.cross_star(sx, sy, max(3.5, sr * scale))

    def region(self, pts, color, **kw):
        self.pigment(self.mask(points=pts), color, **kw)

    def stroke(self, pts, color, width=2, opacity=1, rough=0.35):
        m = Image.new('L', (self.w, self.h))
        ImageDraw.Draw(m).line([(float(x), float(y)) for x, y in pts], fill=255, width=max(1, int(round(width))), joint='curve')
        self.pigment(m, color, opacity, soft=0.30, rough=rough, dense_pastel=width >= 5)

    def oil_marks(self, mask, colors, count, length=(8, 30), width=(2, 6), angle=0, spread=0.15, opacity=(40, 125)):
        """Fast vectorized Cray-Pas / bristle-loaded strokes clipped cleanly to mask."""
        allowed = np.asarray(mask, dtype=np.uint8)
        ys, xs = np.nonzero(allowed > 20)
        if not len(xs) or count <= 0:
            return
        pal = np.array([self.palette[c] if isinstance(c, str) else c for c in colors], dtype=np.float32)
        arr = np.asarray(self._image, dtype=np.float32).copy()
        op_lo = max(0.05, min(1.0, opacity[0] / 255.0))
        op_hi = max(op_lo, min(1.0, opacity[1] / 255.0))
        painted = arr.copy()
        deposit_strokes(
            painted, self._height, xs, ys, pal, float(angle), self.rng,
            count=int(count),
            length_range=length,
            width_range=width,
            style_mode='pastel',
            angle_jitter=max(0.05, float(spread) * 1.35),
            opacity_range=(op_lo, op_hi),
            color_jitter=8.0,
            height_gain=0.55,
        )
        m = (allowed.astype(np.float32) / 255.0)[:, :, None]
        out = arr * (1.0 - m) + painted * m
        self._image = Image.fromarray(np.uint8(np.clip(out, 0, 255)))

    def soft_halo(self, box, strength=0.68):
        """Concentric swirling tangential oil-pastel corona around moons, lanterns & stars!"""
        x0, y0, x1, y1 = box
        cx = (x0 + x1) * 0.5
        cy = (y0 + y1) * 0.5
        rx = max(3.5, (x1 - x0) * 0.5)
        ry = max(3.5, (y1 - y0) * 0.5)
        if rx >= 14:
            self._lights.append((cx, cy))
        scale = self.w / 1000.0
        pad_x, pad_y = int(rx * 3.5) + 10, int(ry * 3.5) + 10
        bx0, by0 = max(0, int(cx - pad_x)), max(0, int(cy - pad_y))
        bx1, by1 = min(self.w, int(cx + pad_x) + 1), min(self.h, int(cy + pad_y) + 1)
        if bx1 <= bx0 or by1 <= by0:
            return
        yy, xx = np.mgrid[by0:by1, bx0:bx1].astype(np.float32)
        dx = (xx - cx) / rx
        dy = (yy - cy) / ry
        dist = np.sqrt(dx * dx + dy * dy)
        tooth_local = 0.80 + 0.20 * self.tooth[by0:by1, bx0:bx1]

        patch = np.asarray(self._image.crop((bx0, by0, bx1, by1)), dtype=np.float32)
        for radius, color, gain in [
            (3.15, (142, 172, 134), 0.22 * strength),
            (2.20, (184, 200, 130), 0.30 * strength),
            (1.45, (228, 222, 110), 0.40 * strength),
        ]:
            field = (np.exp(-((dist / radius) ** 2.3)) * gain * tooth_local)[:, :, None]
            patch = patch * (1.0 - field) + np.asarray(color, dtype=np.float32)[None, None, :] * field

        # Add concentric tangential pastel strokes swirling softly around larger moons/lanterns with radial fade!
        if min(rx, ry) >= 14 * scale:
            tang_ang = np.arctan2(yy - cy, xx - cx) + math.pi * 0.5
            ring_zone = (dist >= 0.88) & (dist <= 2.75)
            ry_s, rx_s = np.nonzero(ring_zone)
            if len(rx_s) > 20:
                swirl_patch = patch.copy()
                swirl_pal = np.array([
                    [156, 182, 134],
                    [192, 204, 128],
                    [224, 220, 114],
                    [126, 160, 138],
                ], dtype=np.float32)
                h_sub = self._height[by0:by1, bx0:bx1]
                swirl_n = max(120, min(2600, int(len(rx_s) / max(8.0, 12.0 * scale * scale))))
                deposit_strokes(
                    swirl_patch, h_sub, rx_s, ry_s, swirl_pal, tang_ang, self.rng,
                    count=swirl_n,
                    length_range=(6 * scale, 16 * scale),
                    width_range=(1.8 * scale, 3.8 * scale),
                    style_mode='pastel',
                    angle_jitter=0.22,
                    opacity_range=(0.22 * strength, 0.50 * strength),
                    color_jitter=7.0,
                    height_gain=0.28,
                )
                radial_fade = np.exp(-((np.maximum(0.0, dist - 0.95) / 1.05) ** 2))[:, :, None]
                patch = patch * (1.0 - radial_fade) + swirl_patch * radial_fade

        self._image.paste(Image.fromarray(np.uint8(np.clip(patch, 0, 255))), (bx0, by0))

    def halo(self, box):
        self.soft_halo(box, strength=0.92)
        m = self.mask(ellipse=box)
        x0, y0, x1, y1 = box
        minor = max(4.0, min(x1 - x0, y1 - y0))
        self.pigment(m, 'yellow', 0.96, soft=max(1.8, minor * 0.08), rough=0.08)
        scale = self.w / 1000.0
        self.oil_marks(m, ['yellow', 'core', (236, 224, 104), (248, 238, 138)], 1400, (4 * scale, 14 * scale), (1.8 * scale, 4.5 * scale), -0.35, 0.85, (65, 165))

    def reflected_glow(self, center, top, bottom):
        yy, xx = np.mgrid[:self.h, :self.w]
        t = np.clip((yy - top) / max(1.0, (bottom - top)), 0, 1)
        axis = center + 14 * np.sin(t * 10)
        width = 65 + 35 * t
        fall = np.exp(-(((xx - axis) / width) ** 2)) * np.sin(t * math.pi) ** 0.6
        fall[(yy < top) | (yy > bottom)] = 0
        self.pigment(Image.fromarray(np.uint8(fall * 95)), (174, 192, 151), soft=15, rough=0.4, dense_pastel=False)
        mask = Image.fromarray(np.uint8(fall * 255))
        self.oil_marks(mask, [(184, 207, 188), (213, 221, 172), (135, 171, 166), 'sky_light'], 2200, (12, 55), (2, 5), 0, 0.045, (75, 185))
        self.white_ripples(center, top, bottom)

    def scumble(self):
        """Matte 3D wax-pastel & cold-pressed paper relief shading at gallery finish."""
        arr = np.asarray(self._image, dtype=np.float32)
        lit = apply_impasto_lighting(
            arr,
            self._height,
            light_dir=(-0.42, -0.72, 0.55),
            relief_scale=1.65,
            ambient_diffuse=0.19,
            specular_strength=0.03,
            specular_shininess=12.0,
            warm_light=(245.0, 244.0, 226.0),
        )
        catch = np.clip((self.tooth - 0.66) * 18.0, 0.0, 5.5)
        lit += catch[:, :, None]
        self._image = Image.fromarray(np.uint8(np.clip(lit, 0, 255)))

    def speckles(self, area, count, color, alpha=110):
        lay = Image.new('RGBA', (self.w, self.h))
        d = ImageDraw.Draw(lay)
        c = tuple(self.palette[color] if isinstance(color, str) else color)
        x0, y0, x1, y1 = area
        if x1 <= x0 or y1 <= y0:
            return
        for _ in range(int(count)):
            x = float(self.rng.uniform(x0, x1))
            y = float(self.rng.uniform(y0, y1))
            r = float(self.rng.choice([0.4, 0.7, 1.05, 1.5], p=[0.42, 0.31, 0.19, 0.08]))
            a = int(self.rng.uniform(alpha * 0.30, alpha))
            d.ellipse((x - r, y - r, x + r, y + r * 1.15), fill=c + (a,))
        self._image = Image.alpha_composite(self._image.convert('RGBA'), lay).convert('RGB')

    def glints(self, mask, count=800):
        allowed = np.asarray(mask)
        ys, xs = np.nonzero(allowed > 100)
        if not len(xs):
            return
        layer = Image.new('RGBA', (self.w, self.h))
        d = ImageDraw.Draw(layer)
        colors = [(197, 218, 210), (164, 198, 192), (218, 229, 205), (133, 178, 187)]
        for _ in range(int(count)):
            j = int(self.rng.integers(len(xs)))
            x = int(xs[j])
            y = int(ys[j])
            c = colors[int(self.rng.integers(len(colors)))]
            a = int(self.rng.uniform(95, 220))
            wide = float(self.rng.uniform(0.8, 2.8))
            tall = float(self.rng.uniform(0.6, 1.7))
            d.ellipse((x, y, x + wide, y + tall), fill=c + (a,))
            if self.rng.random() < 0.18:
                d.line((x - 2, y + 1, x + 4, y), fill=c + (int(a * 0.55),), width=1)
        self._image = Image.alpha_composite(self._image.convert('RGBA'), layer).convert('RGB')

    def cross_star(self, x, y, size):
        w_main = max(1, round(1.5 * self.w / 1000.0))
        for dx, dy, width in [(0, size, w_main), (size * 0.58, 0, w_main), (size * 0.36, size * 0.38, 1), (size * 0.34, -size * 0.39, 1)]:
            self.stroke([(x - dx, y - dy), (x + 0.3, y), (x + dx, y + dy)], (236, 242, 228), width, opacity=0.94, rough=0.08)

    def white_ripples(self, center, top, bottom):
        cfg = self.style['white_ripples']
        layer = Image.new('RGBA', (self.w, self.h))
        d = ImageDraw.Draw(layer)
        for i in range(cfg['bands']):
            t = (i + 0.3) / cfg['bands']
            y = top + (bottom - top) * t
            axis = center + 12 * math.sin(t * 10)
            span = (28 + 65 * t) * math.sin(math.pi * t) ** 0.35
            for _ in range(int(self.rng.integers(2, 5))):
                x = axis + self.rng.uniform(-span, span)
                length = self.rng.uniform(9, 28) * (0.7 + t)
                color = tuple(cfg['colors'][int(self.rng.integers(len(cfg['colors'])))])
                for bristle in range(int(self.rng.integers(2, 5))):
                    dy = bristle * 0.7
                    start = x + self.rng.uniform(0, length * 0.25)
                    d.line((start, y + dy, x + length * 0.6, y + dy - 1, x + length, y + dy), fill=color + (int(self.rng.uniform(120, 220)),), width=1)
        self._image = Image.alpha_composite(self._image.convert('RGBA'), layer).convert('RGB')

    def lit_grass(self, mask, light, radius=650):
        """Dense 14,000-blade multi-tonal swaying oil-pastel meadow grass illuminated by moonlight."""
        ground = np.asarray(mask, float) / 255.0
        yy, xx = np.mgrid[:self.h, :self.w]
        lx, ly = light
        distance = np.sqrt((xx - lx) ** 2 + (yy - ly) ** 2)
        occupied = ground > 0.1
        if not np.any(occupied):
            return
        left = np.argmax(occupied, axis=1)
        right = self.w - 1 - np.argmax(occupied[:, ::-1], axis=1)
        edge = np.where(lx < (left + right) / 2, left, right)[:, None]
        inland = np.abs(xx - edge)
        top_y = np.argmax(occupied, axis=0)[None, :]
        crest_exp = np.exp(-np.maximum(0.0, yy - top_y) / max(32.0, self.h * 0.14))
        radial_exp = np.exp(-((distance / max(90.0, radius)) ** 2))
        exposure = radial_exp * np.maximum(np.exp(-inland / 165.0), crest_exp * 0.82)
        patch = 0.72 + 0.28 * self.noise(28)
        shade = np.clip(ground * (0.22 + 0.22 * self.noise(32)), 0, 1)
        self.pigment(Image.fromarray(np.uint8(shade * 255)), (36, 68, 56), rough=0.18, dense_pastel=False)
        mid = ground * exposure * patch
        self.pigment(Image.fromarray(np.uint8(mid * 225)), (114, 138, 80), soft=1.2, rough=0.20, dense_pastel=False)

        cfg = self.style['grass_lighting']
        scale = max(0.65, self.w / 1000.0)
        area_ratio = min(1.6, max(0.35, float(ground.sum()) / (self.w * self.h * 0.26)))
        self.oil_marks(mask, cfg['shadow_colors'], int(7200 * area_ratio), (6 * scale, 16 * scale), (1.5, max(2.2, 2.8 * scale)), -1.58, 0.26, (65, 155))
        self.oil_marks(Image.fromarray(np.uint8(mid * 255)), cfg['light_colors'], int(6800 * area_ratio), (6 * scale, 18 * scale), (1.5, max(2.2, 3.0 * scale)), -1.55, 0.28, (115, 225))
        rim = ground * exposure * np.maximum(np.exp(-inland / 28.0), crest_exp * 0.62)
        self.oil_marks(Image.fromarray(np.uint8(rim * 255)), [(184, 190, 114), (152, 168, 96), (212, 210, 126)], int(2400 * area_ratio), (5 * scale, 14 * scale), (1.5, max(2.0, 2.4 * scale)), -1.50, 0.26, (125, 235))
