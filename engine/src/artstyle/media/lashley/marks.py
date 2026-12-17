"""Museum-grade Christine Lashley Plein-Air Nocturne Oil Impasto:
50,000-stroke warm/cool broken-color Impressionist optical mosaic, contour-chisel edges, and 3D knife impasto relief.
"""
from PIL import Image, ImageDraw, ImageColor, ImageFilter
import math
import random
import numpy as np
from .._brush_physics import (
    contour_flow_field,
    volumetric_form_field,
    soft_underpaint_mask,
    flow_bristle_wash,
    deposit_strokes,
    apply_impasto_lighting,
    hsv_harmonize_family,
    paint_oil_multizone,
)


def ensure_lashley_height(im):
    h_buf = getattr(im, '_lashley_height', None)
    if h_buf is None or h_buf.shape != (im.size[1], im.size[0]):
        h_buf = np.zeros((im.size[1], im.size[0]), dtype=np.float32)
        im._lashley_height = h_buf
    return h_buf


def _broken_color_family(pal, surface='architecture'):
    """Synthesize a continuous HSV-space Lashley Impressionist broken-color family.

    Anchored to Christine Lashley's actual twilight oil HSV manifold:
    - Sky: luminous periwinkle-cobalt (H~226, S~0.42, V~0.75-0.88), gentle cool/warm air shift
    - Ground/Snow: cool slate-violet shadows (H~265) meeting warm ochre/amber reflections (H~22)
    - Foliage/Lights: rich plum-evergreen shadows -> vibrant cadmium-lemon impasto highlights (H~50)
    - Architecture: deep plum-indigo shadows (H~278) -> warm burnt-sienna/amber lit planes (H~30)
    """
    rgb_list = [ImageColor.getrgb(c) if isinstance(c, str) else tuple(int(v) for v in c) for c in pal]
    arr = np.asarray(rgb_list, dtype=np.float32)
    if surface == 'sky':
        return hsv_harmonize_family(
            arr, shadow_hue=234.0, hilite_hue=214.0, hue_pull=0.22,
            value_span=0.09, sat_shadow_boost=0.04, sat_hilite_shift=-0.05, hue_spread=6.5,
        )
    if surface == 'ground_snow':
        return hsv_harmonize_family(
            arr, shadow_hue=258.0, hilite_hue=26.0, hue_pull=0.26,
            value_span=0.13, sat_shadow_boost=0.05, sat_hilite_shift=-0.03, hue_spread=9.5,
        )
    if surface == 'steam_mist':
        return hsv_harmonize_family(
            arr, shadow_hue=238.0, hilite_hue=42.0, hue_pull=0.18,
            value_span=0.08, sat_shadow_boost=0.02, sat_hilite_shift=-0.06, hue_spread=6.0,
        )
    if surface == 'foliage_lights':
        return hsv_harmonize_family(
            arr, shadow_hue=282.0, hilite_hue=50.0, hue_pull=0.28,
            value_span=0.16, sat_shadow_boost=0.06, sat_hilite_shift=-0.02, hue_spread=12.0,
        )
    return hsv_harmonize_family(
        arr, shadow_hue=276.0, hilite_hue=34.0, hue_pull=0.24,
        value_span=0.14, sat_shadow_boost=0.05, sat_hilite_shift=-0.04, hue_spread=10.0,
    )


def _classify_surface(n, w, h, bx0, by0, bx1, by1, area_frac):
    """Differentiate sky, ground/snow/pavement, steam/mist, foliage/lights, and architecture."""
    if n.get('surface') is not None:
        return n['surface']
    mat = str(n.get('material', 'paint')).lower()
    role = str(n.get('role', '')).lower()
    oid = str(n.get('op_id', '')).lower()
    ww, hh = max(1, bx1 - bx0), max(1, by1 - by0)
    cy = (by0 + by1) * 0.5

    if any(tok in oid for tok in ('steam', 'smoke', 'mist', 'vapor', 'cloud', 'glow', 'halo', 'beam')):
        return 'steam_mist'
    if any(tok in oid for tok in ('flake', 'snowflake', 'spark', 'star')):
        return 'foliage_lights'
    if any(tok in oid for tok in ('snow', 'ground', 'platform', 'plat/', 'floor', 'road', 'pavement', 'track', 'ballast', 'plaza', 'street', 'water', 'pond', 'ice', 'drift', 'reflect')):
        return 'ground_snow'
    if mat == 'sky' or role == 'sky' or any(tok in oid for tok in ('sky', 'zenith', 'twilight', 'night_air')) or (by0 <= 4 and ww >= w * 0.72 and by1 <= h * 0.45):
        return 'sky'
    if mat == 'lit_foliage' or role in ('tree', 'evergreen') or (any(tok in oid for tok in ('tree', 'pine', 'foliage', 'wreath', 'bush')) and not any(tok in oid for tok in ('roof', 'soffit', 'awning', 'station'))):
        return 'foliage_lights'
    if role in ('snow', 'shadow') and ww > hh * 1.45 and cy > h * 0.48:
        return 'ground_snow'
    if role in ('light', 'light_core', 'gold_light', 'warm_amber') and area_frac < 0.04:
        return 'foliage_lights'
    return 'architecture'


def dab(im, x, y, size, c, angle, r):
    d = ImageDraw.Draw(im, 'RGBA')
    col = ImageColor.getrgb(c) if isinstance(c, str) else tuple(int(v) for v in c)
    le = max(1.5, float(size))
    wi = max(1.1, le * r.uniform(0.40, 0.74))
    ux, uy = math.cos(angle), math.sin(angle)
    vx, vy = -uy, ux
    pts = []
    for j in range(12):
        theta = j * math.tau / 12.0
        ca, sa = math.cos(theta), math.sin(theta)
        sq = 1.0 / max(0.78, (abs(ca) ** 2.8 + abs(sa) ** 2.8) ** (1.0 / 2.8))
        rad = r.uniform(0.88, 1.10) * min(1.12, sq * 0.94)
        a = ca * 0.5 * rad
        b = sa * 0.5 * rad
        pts.append((x + ux * le * a + vx * wi * b, y + uy * le * a + vy * wi * b))
    shift = r.randint(-9, 10)
    body = (
        max(0, min(255, col[0] + shift)),
        max(0, min(255, col[1] + shift // 2)),
        max(0, min(255, col[2] - shift // 2)),
    )
    alpha = r.randint(195, 248)
    d.polygon(pts, fill=body + (alpha,))
    if le >= 2.8:
        ridge_col = tuple(min(255, v + 20) for v in body)
        trough_col = tuple(max(0, v - 16) for v in body)
        off_r = wi * 0.34
        d.line(
            [(x - ux * le * 0.38 + vx * off_r, y - uy * le * 0.38 + vy * off_r),
             (x + ux * le * 0.40 + vx * off_r, y + uy * le * 0.40 + vy * off_r)],
            fill=ridge_col + (145,),
            width=1,
        )
        d.line(
            [(x - ux * le * 0.35 - vx * off_r, y - uy * le * 0.35 - vy * off_r),
             (x + ux * le * 0.35 - vx * off_r, y + uy * le * 0.35 - vy * off_r)],
            fill=trough_col + (105,),
            width=1,
        )
    h_buf = ensure_lashley_height(im)
    w_im, h_im = im.size
    rad = int(max(le, wi) * 0.48) + 1
    ix0, ix1 = max(0, int(x) - rad), min(w_im, int(x) + rad + 1)
    iy0, iy1 = max(0, int(y) - rad), min(h_im, int(y) + rad + 1)
    if ix1 > ix0 and iy1 > iy0:
        h_buf[iy0:iy1, ix0:ix1] += (alpha / 255.0) * min(0.95, 0.28 + le * 0.025)


def shape(im, n, s, r):
    """High-density plein-air broken-color mosaic + contour-hugging chisel strokes + 3D heightfield."""
    w, h = im.size
    h_global = ensure_lashley_height(im)
    pts_px = [(x * w, y * h) for x, y in n['points']]
    xs_p = [p[0] for p in pts_px]
    ys_p = [p[1] for p in pts_px]
    bx0, by0 = max(0, int(math.floor(min(xs_p)))), max(0, int(math.floor(min(ys_p))))
    bx1, by1 = min(w, int(math.ceil(max(xs_p))) + 1), min(h, int(math.ceil(max(ys_p))) + 1)
    if bx1 <= bx0 or by1 <= by0:
        return
    ww, hh = max(1, bx1 - bx0), max(1, by1 - by0)
    minor = min(ww, hh)
    area_frac = (ww * hh) / max(1.0, float(w * h))

    pal = s['palette'].get(n['palette'], [n['palette']])
    surface = _classify_surface(n, w, h, bx0, by0, bx1, by1, area_frac)
    pal_arr = _broken_color_family(pal, surface=surface)

    s_lo, s_hi = n.get('size', [8, 24])
    max_dab = min(float(s_hi), max(2.2, minor * 0.68))
    min_dab = min(float(s_lo), max(1.5, max_dab * 0.45))

    pad = 0 if surface == 'sky' else max(3, min(14, int(max_dab * 0.68) + 3))
    px0, py0 = max(0, bx0 - pad), max(0, by0 - pad)
    px1, py1 = min(w, bx1 + pad), min(h, by1 + pad)
    pw, ph = px1 - px0, py1 - py0

    local_pts = [(x - px0, y - py0) for x, y in pts_px]
    mask = Image.new('L', (pw, ph), 0)
    ImageDraw.Draw(mask).polygon(local_pts, fill=255)
    mask_u8 = np.asarray(mask, dtype=np.uint8)
    ys_in, xs_in = np.nonzero(mask_u8 >= 64)
    if len(xs_in) == 0:
        return

    base_angle = float(n.get('angle', -0.6))
    angle_jitter = 0.46
    fill_ratio = len(xs_in) / max(1.0, float(ww * hh))
    aspect = ww / max(1.0, float(hh))
    is_round = (surface not in ('sky', 'ground_snow') and 0.68 <= aspect <= 1.48 and fill_ratio >= 0.58 and max(ww, hh) <= w * 0.28)
    is_lamp_pool = ('lamp_pool' in str(n.get('op_id', '')).lower() or 'reflect' in str(n.get('op_id', '')).lower())

    if surface == 'sky':
        # Sweeping broad twilight sky brushwork (like 189694's diagonal periwinkle sky)
        base_angle = -0.34 if abs(base_angle - (-0.6)) < 1e-3 else base_angle
        angle_jitter = 0.16
    elif surface == 'ground_snow':
        # Authentic Lashley ground: expressive diagonal-to-horizontal interlocking strokes + vertical wet reflections (NOT rigid scanlines!)
        base_angle = -0.18 if abs(base_angle - (-0.6)) < 1e-3 else base_angle
        angle_jitter = 0.38
    elif surface == 'steam_mist':
        base_angle = -0.22
        angle_jitter = 0.28
    elif abs(base_angle - (-0.6)) < 1e-3 and minor < 44 and not is_round:
        if ww > hh * 2.0:
            arr = np.asarray(local_pts, dtype=float)
            c = arr - arr.mean(axis=0)
            vals, vecs = np.linalg.eigh((c.T @ c) / max(1, len(arr)))
            vx, vy = vecs[:, int(np.argmax(vals))]
            base_angle = float(math.atan2(vy, vx))
            angle_jitter = 0.16
        elif hh > ww * 2.0:
            base_angle = 1.54
            angle_jitter = 0.16

    np_rng = np.random.default_rng(r.randrange(1 << 30))
    if surface == 'sky':
        yy_s, xx_s = np.mgrid[:ph, :pw].astype(np.float32)
        yn_s = yy_s / max(1.0, float(ph))
        xn_s = xx_s / max(1.0, float(pw))
        angles = (base_angle + 0.14 * np.sin(xn_s * 3.8 + yn_s * 2.1)).astype(np.float32)
        # Gentle zenith-to-horizon luminance gradient across sky (brighter near horizon, richer cobalt aloft)
        shade = ((yn_s - 0.45) * 0.65).astype(np.float32)
        bounce = np.zeros_like(shade)
    elif is_round:
        # True concentric circular oil brushwork following round forms (smokebox, wheels, buffers, clock, lamps)!
        _, shade, bounce, _ = volumetric_form_field(
            mask_u8,
            default_angle=0.0,
            smooth_px=max(1.2, min(4.5, minor * 0.16)),
            light_vec=(-0.38, -0.76),
        )
        yy_r, xx_r = np.mgrid[:ph, :pw].astype(np.float32)
        cx_r = (bx0 + bx1) * 0.5 - px0
        cy_r = (by0 + by1) * 0.5 - py0
        angles = (np.arctan2(yy_r - cy_r, xx_r - cx_r) + math.pi * 0.5).astype(np.float32)
        angle_jitter = 0.14
    elif surface == 'ground_snow':
        angles, shade, bounce, _ = volumetric_form_field(
            mask_u8,
            default_angle=base_angle,
            smooth_px=max(2.0, min(6.5, minor * 0.18)),
            light_vec=(-0.22, -0.82),
        )
        # Organic flowing ground brushwork (gentle perspective sweep, not flat horizontal lines!)
        yy_g, xx_g = np.mgrid[:ph, :pw].astype(np.float32)
        angles = (base_angle + 0.34 * np.sin(xx_g / max(24.0, pw * 0.22) + yy_g / max(18.0, ph * 0.28))).astype(np.float32)
        yn_g = np.linspace(-0.5, 0.5, ph, dtype=np.float32)[:, None]
        shade = np.clip(shade * 0.48 - yn_g * 0.35, -1.0, 1.0)
    else:
        angles, shade, bounce, _ = volumetric_form_field(
            mask_u8,
            default_angle=base_angle,
            smooth_px=max(1.5, min(5.5, minor * 0.16)),
            light_vec=(-0.38, -0.76),
        )

    patch_orig = np.asarray(im.crop((px0, py0, px1, py1)), dtype=np.float32)
    h_orig = h_global[py0:py1, px0:px1].copy()

    # 1. Softly feathered 3D volumetric broken-color underpainting (dissolves rigid polygon borders!)
    mean_c = pal_arr[:len(pal)].mean(axis=0)[None, None, :]
    if surface == 'sky':
        under_rgb = np.clip(
            mean_c + shade[..., None] * np.array([14.0, 16.0, 12.0], dtype=np.float32),
            0.0, 255.0,
        )
        washed, wash_h = flow_bristle_wash(
            under_rgb, angles, np_rng,
            steps=10, bristle_scale=2.2, color_jitter=5.5, ridge_strength=0.14,
        )
    elif surface == 'ground_snow':
        under_rgb = np.clip(
            mean_c
            + shade[..., None] * np.array([15.0, 11.0, 4.0], dtype=np.float32)
            + bounce[..., None] * np.array([-4.0, 4.0, 14.0], dtype=np.float32),
            0.0, 255.0,
        )
        washed, wash_h = flow_bristle_wash(
            under_rgb, angles, np_rng,
            steps=9, bristle_scale=1.9, color_jitter=8.5, ridge_strength=0.28,
        )
    elif surface == 'steam_mist':
        under_rgb = np.clip(mean_c + shade[..., None] * 10.0, 0.0, 255.0)
        washed, wash_h = flow_bristle_wash(
            under_rgb, angles, np_rng,
            steps=8, bristle_scale=2.0, color_jitter=5.0, ridge_strength=0.12,
        )
    else:
        under_rgb = np.clip(
            mean_c
            + shade[..., None] * np.array([18.0, 14.0, 7.0], dtype=np.float32)
            + bounce[..., None] * np.array([-3.0, 5.0, 14.0], dtype=np.float32),
            0.0, 255.0,
        )
        washed, wash_h = flow_bristle_wash(
            under_rgb, angles, np_rng,
            steps=8, bristle_scale=max(1.1, min(2.2, minor * 0.08)),
            color_jitter=11.0 if area_frac > 0.08 else 8.5,
            ridge_strength=0.44,
        )

    if surface == 'sky':
        soft_core = mask_u8.astype(np.float32) / 255.0
        # Softly feather the bottom edge of upper zenith sky bands so twilight transitions seamlessly!
        if by0 <= 6 and by1 < h * 0.45 and ph >= 16:
            fade_rows = max(8, int(ph * 0.48))
            ramp = np.linspace(1.0, 0.0, fade_rows, dtype=np.float32)[:, None]
            soft_core[ph - fade_rows:ph, :] *= ramp
    else:
        soft_core = soft_underpaint_mask(mask, minor)
        if n.get('semantic_routed'):
            soft_core = np.maximum(soft_core, mask_u8.astype(np.float32)/255.0*.96)
    live_rgb = patch_orig * (1.0 - soft_core[:, :, None]) + washed * soft_core[:, :, None]
    live_h = h_orig * (1.0 - soft_core * (0.20 if surface == 'sky' else 0.42)) + wash_h * soft_core

    if minor >= 5.5:
        spacing = float(n.get('spacing', 35.0))
        if surface == 'sky':
            # Expressive sweeping alla-prima flat-brush oil strokes in Lashley's periwinkle-cobalt sky (matching the style study!)
            res_s = max(0.4, min(1.5, w / 960.0))
            sky_cnt = max(200, min(3200, int(len(xs_in) / max(16.0, spacing * 0.52))))
            deposit_strokes(
                live_rgb, live_h, xs_in, ys_in, pal_arr, angles, np_rng,
                count=sky_cnt,
                length_range=(18.0 * res_s, 48.0 * res_s),
                width_range=(6.0 * res_s, 15.0 * res_s),
                style_mode='filbert',
                angle_jitter=0.22,
                opacity_range=(0.36, 0.70),
                height_gain=0.38,
                shade_map=shade,
                form_contrast=16.5,
                hsv_jitter=(7.0, 0.05, 0.045),
            )
        elif surface == 'steam_mist':
            mist_cnt = max(40, min(1400, int(len(xs_in) / max(14.0, spacing * 0.5))))
            deposit_strokes(
                live_rgb, live_h, xs_in, ys_in, pal_arr, angles, np_rng,
                count=mist_cnt,
                length_range=(14.0, 36.0),
                width_range=(7.0, 18.0),
                style_mode='wash',
                angle_jitter=0.30,
                opacity_range=(0.26, 0.56),
                height_gain=0.16,
                shade_map=shade,
                form_contrast=10.0,
                hsv_jitter=(6.0, 0.04, 0.04),
            )
        elif surface == 'ground_snow':
            # Authentic Lashley ground (matching 189694): expressive multi-directional diagonal & cross-brushed planes
            # + vertical wet-mirror reflection strokes (NEVER rigid horizontal scanlines!)
            gnd_cnt = max(80, min(6200, int(len(xs_in) / max(7.0, spacing * 0.26))))
            # Pass 1: Broad expressive interlocking wet-snow / stone planes (chunkier diagonal + cross-angle brushwork)
            deposit_strokes(
                live_rgb, live_h, xs_in, ys_in, pal_arr, angles, np_rng,
                count=int(gnd_cnt * 0.68),
                length_range=(max(8.0, min_dab * 1.05), max(18.0, max_dab * 1.25)),
                width_range=(max(2.6, min_dab * 0.42), max(5.2, max_dab * 0.42)),
                style_mode='filbert',
                angle_jitter=0.42,
                opacity_range=(0.45, 0.78),
                height_gain=0.40,
                shade_map=shade,
                bounce_map=bounce,
                form_contrast=19.0,
                hsv_jitter=(9.0, 0.055, 0.045),
            )
            # Pass 2: Vertical wet-pavement reflection strokes (signature Lashley wet-ground sparkle like 189694!)
            if minor >= 12:
                v_cnt = max(24, int(gnd_cnt * (0.45 if is_lamp_pool else 0.24)))
                deposit_strokes(
                    live_rgb, live_h, xs_in, ys_in, pal_arr[-4:], 1.57, np_rng,
                    count=v_cnt,
                    length_range=(max(6.0, min_dab * 0.85), max(16.0, max_dab * 1.15)),
                    width_range=(1.8, 4.0),
                    style_mode='oil' if not is_lamp_pool else 'knife',
                    angle_jitter=0.18,
                    opacity_range=(0.34, 0.68),
                    height_gain=0.58 if is_lamp_pool else 0.42,
                    shade_map=shade,
                    form_contrast=18.0,
                    hsv_jitter=(8.0, 0.05, 0.045),
                )
        elif is_round and minor < 14:
            # Crisp round oil dabs for small circles (buffers, small lamps, snowflakes — never stretched flat bars!)
            deposit_strokes(
                live_rgb, live_h, xs_in, ys_in, pal_arr, angles, np_rng,
                count=max(12, min(140, len(xs_in) // 2)),
                length_range=(max(2.0, minor * 0.35), max(3.5, minor * 0.58)),
                width_range=(max(1.8, minor * 0.32), max(3.2, minor * 0.52)),
                style_mode='filbert',
                angle_jitter=0.45,
                opacity_range=(0.68, 0.94),
                height_gain=0.72,
                shade_map=shade,
                form_contrast=20.0,
                hsv_jitter=(6.0, 0.04, 0.04),
            )
        elif surface == 'foliage_lights':
            # Thick, juicy, high-relief palette-knife impasto slabs (the iconic Lashley centerpiece!)
            eff_cell = max(2.2, (spacing / 6.8) * ((max_dab / max(4.0, float(s_hi))) ** 1.2))
            count_main = max(24, min(11000, int(len(xs_in) / eff_cell)))
            w_hi = max(2.0, max_dab * 0.50)
            w_lo = max(1.5, min_dab * 0.46)
            deposit_strokes(
                live_rgb, live_h, xs_in, ys_in, pal_arr, angles, np_rng,
                count=count_main,
                length_range=(min_dab, max_dab),
                width_range=(w_lo, w_hi),
                style_mode='knife',
                angle_jitter=0.58,
                opacity_range=(0.72, 0.96),
                height_gain=1.15,
                shade_map=shade,
                bounce_map=bounce,
                form_contrast=25.0,
                hsv_jitter=(11.0, 0.08, 0.06),
            )
            if minor >= 9:
                ey, ex = np.nonzero((mask_u8 >= 36) & (mask_u8 <= 212))
                if len(ex) >= 8:
                    deposit_strokes(
                        live_rgb, live_h, ex, ey, pal_arr, angles, np_rng,
                        count=max(12, min(1200, int(len(ex) / max(2.0, w_lo * 0.85)))),
                        length_range=(max(2.0, min_dab * 0.65), max(3.2, max_dab * 0.72)),
                        width_range=(max(1.4, w_lo * 0.7), max(2.2, w_hi * 0.75)),
                        style_mode='knife',
                        angle_jitter=0.45,
                        opacity_range=(0.52, 0.88),
                        height_gain=1.05,
                        shade_map=shade,
                        form_contrast=24.0,
                        hsv_jitter=(10.0, 0.07, 0.05),
                    )
        else:
            # Architecture, trains, figures & structural props: fat-over-lean multi-zone oil + warm specular highlights!
            density_boost = 6.0 if area_frac > 0.12 else 5.0
            eff_cell = max(2.5, (spacing / density_boost) * ((max_dab / max(4.0, float(s_hi))) ** 1.25))
            count_main = max(22, min(9000, int(len(xs_in) / eff_cell)))
            w_hi = max(1.8, max_dab * 0.44)
            w_lo = max(1.4, min_dab * 0.42)
            # Glossy/metallic/curved forms (trains, glass, roofs, furniture) catch stronger warm oil highlights!
            oid_l = str(n.get('op_id', '')).lower()
            hi_str = 0.44 if any(t in oid_l for t in ('boiler', 'loco', 'coach', 'piano', 'bench', 'luggage', 'case', 'roof', 'fascia', 'table', 'pot', 'lamp', 'clock', 'sign')) else 0.28
            hi_str=n.get('highlight_strength',hi_str)
            paint_oil_multizone(
                live_rgb, live_h, mask_u8, pal_arr, angles, shade, bounce, np_rng,
                min_len=min_dab, max_len=max_dab,
                min_wid=w_lo, max_wid=w_hi,
                base_count=count_main,
                angle_jitter=angle_jitter * 0.65,
                mid_style='oil',
                hilite_hue=44.0,
                hilite_strength=hi_str,
                form_contrast=23.0,
                hsv_jitter=(8.0, 0.055, 0.045),
            )
            if minor >= 9:
                ey, ex = np.nonzero((mask_u8 >= 36) & (mask_u8 <= 212))
                if len(ex) >= 8:
                    deposit_strokes(
                        live_rgb, live_h, ex, ey, pal_arr, angles, np_rng,
                        count=max(10, min(1100, int(len(ex) / max(2.2, w_lo * 0.9)))),
                        length_range=(max(2.0, min_dab * 0.65), max(3.2, max_dab * 0.68)),
                        width_range=(max(1.4, w_lo * 0.7), max(2.0, w_hi * 0.72)),
                        style_mode='oil',
                        angle_jitter=0.28,
                        opacity_range=(0.40, 0.78),
                        height_gain=0.68,
                        shade_map=shade,
                        bounce_map=bounce,
                        form_contrast=22.0,
                        hsv_jitter=(7.5, 0.05, 0.04),
                    )
    else:
        c_tiny = np.asarray(mask.filter(ImageFilter.GaussianBlur(0.32)), dtype=np.float32) / 255.0
        live_rgb = patch_orig * (1.0 - c_tiny[:, :, None]) + washed * c_tiny[:, :, None]
        live_h = h_orig + wash_h * c_tiny * 0.6

    if surface == 'sky' and by0 <= 6 and by1 < h * 0.45 and ph >= 16:
        fade_rows = max(12, int(ph * 0.52))
        ramp = np.linspace(1.0, 0.0, fade_rows, dtype=np.float32)[:, None, None]
        live_rgb[ph - fade_rows:ph, :, :] = (
            patch_orig[ph - fade_rows:ph, :, :] * (1.0 - ramp)
            + live_rgb[ph - fade_rows:ph, :, :] * ramp
        )
    im.paste(Image.fromarray(np.uint8(np.clip(live_rgb, 0, 255))), (px0, py0))
    h_global[py0:py1, px0:px1] = live_h
