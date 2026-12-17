"""Museum-grade Riona Buthello Atmospheric Oil-on-Linen, Wet Reflections & Optical Bokeh:
wet-into-wet multi-hue filbert brushwork, concentric vinyl/radial flow, wet pavement reflections,
multi-orb optical lens bokeh, and 3D oil impasto + linen weave gallery lighting.
"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from .pigments import resolve_color, mix_stops
from .._brush_physics import apply_impasto_lighting


def water_field(size, rng, scale):
    w, h = size
    a = rng.integers(0, 256, (max(3, int(h / max(1.0, scale))), max(3, int(w / max(1.0, scale)))), dtype=np.uint8)
    return np.asarray(Image.fromarray(a).resize(size, Image.Resampling.BICUBIC), dtype=float) / 255.0 - 0.5


def paint_node(canvas, n, style, rng, height_canvas=None):
    h, w = canvas.shape[:2]
    if n['kind'] == 'wash':
        water = water_field((w, h), rng, 160)
        tide = water_field((w, h), rng, 430)
        yy, _ = np.mgrid[:h, :w]
        position = yy / h + water * style['wash']['warp'] + tide * 0.03
        colors = mix_stops(position, n['stops'], style)
        colors *= 1 + (water * style['wash']['pigment_variation'])[:, :, None]
        pool = water_field((w, h), rng, 70)
        colors += pool[:, :, None] * 2.1
        canvas[:] = np.clip(colors, 0, 255)
        return

    if n['kind'] == 'mass':
        pts_px = [(x * w, y * h) for x, y in n['points']]
        xs_p = [p[0] for p in pts_px]
        ys_p = [p[1] for p in pts_px]
        blur_px = float(n.get('softness', 0.012)) * w
        pad = int(math.ceil(blur_px * 3.0)) + 4
        x0 = max(0, int(math.floor(min(xs_p))) - pad)
        y0 = max(0, int(math.floor(min(ys_p))) - pad)
        x1 = min(w, int(math.ceil(max(xs_p))) + pad + 1)
        y1 = min(h, int(math.ceil(max(ys_p))) + pad + 1)
        if x1 <= x0 or y1 <= y0:
            return
        pw, ph = x1 - x0, y1 - y0
        ss = 2 if min(pw, ph) < 180 else 1
        mask = Image.new('L', (pw * ss, ph * ss), 0)
        ImageDraw.Draw(mask).polygon([((x - x0) * ss, (y - y0) * ss) for x, y in pts_px], fill=255)
        if ss > 1:
            mask = mask.resize((pw, ph), Image.Resampling.BILINEAR)
        if blur_px > 0.08:
            mask = mask.filter(ImageFilter.GaussianBlur(blur_px))
        wet = water_field((pw, ph), rng, max(16.0, min(80.0, max(pw, ph) * 0.35)))
        a = np.clip(np.asarray(mask, dtype=float) / 255.0 * float(n.get('opacity', 0.85)) * (1.0 + wet * 0.08), 0.0, 1.0)
        col = resolve_color(n['role'], style)
        tone = col[None, None, :] * (1.0 + wet[:, :, None] * 0.05)
        patch = canvas[y0:y1, x0:x1]
        patch[:] = patch * (1.0 - a[:, :, None]) + np.clip(tone, 0, 255) * a[:, :, None]
        return

    x, y = n['at']
    rx = max(0.45, float(n['radius']) * w)
    aspect = float(n.get('aspect', 1.0))
    ry = max(0.45, rx * aspect)
    rot = float(n.get('angle', 0.0))
    x *= w
    y *= h
    span = max(rx, ry) * (2.6 if n.get('bokeh', False) else 1.55)
    x0 = max(0, int(x - span))
    x1 = min(w, int(x + span) + 1)
    y0 = max(0, int(y - span))
    y1 = min(h, int(y + span) + 1)
    if x1 <= x0 or y1 <= y0:
        return

    yy, xx = np.mgrid[y0:y1, x0:x1]
    px = xx - x
    py = yy - y
    if abs(rot) > 1e-4:
        cr, sr = math.cos(rot), math.sin(rot)
        rx_coord = (px * cr + py * sr) / rx
        ry_coord = (-px * sr + py * cr) / ry
    else:
        rx_coord = px / rx
        ry_coord = py / ry

    angle = np.arctan2(ry_coord, rx_coord)
    phase = float(rng.uniform(0, math.tau))
    distance = np.sqrt(rx_coord * rx_coord + ry_coord * ry_coord) * (
        1.0 + 0.016 * np.sin(angle * 7 + phase) + 0.010 * np.sin(angle * 13 - phase)
    )
    patch = canvas[y0:y1, x0:x1]
    col = resolve_color(n['role'], style)
    lum = float(col[0] * 0.2126 + col[1] * 0.7152 + col[2] * 0.0722) / 255.0

    if not n.get('rim', True):
        soft = float(n.get('softness', 0.32))
        disc = 1.0 / (1.0 + np.exp(np.clip((distance - 0.91) / max(0.02, soft), -50, 50)))
        a = disc * float(n.get('opacity', 0.7))
        patch[:] = patch * (1.0 - a[:, :, None]) + col * a[:, :, None]
        return

    cfg = style['oil_dab']
    wet = water_field((x1 - x0, y1 - y0), rng, max(3.5, max(rx, ry) * 0.32))
    edge = distance + wet * 0.028
    soft = cfg['edge_softness'] + max(0.0, 5.0 - min(rx, ry)) * 0.008
    if n.get('soft_oil', False):
        soft = max(soft, float(n.get('softness', 0.10)))
    disc = 1.0 / (1.0 + np.exp(np.clip((edge - 0.94) / soft, -50, 50)))
    pressure = cfg['opacity'] * (0.82 + 0.18 * min(1.0, float(n.get('opacity', 0.75)) / 0.85))
    if n.get('soft_oil', False):
        pressure = cfg['opacity'] * float(n.get('opacity', 0.85))
    a = disc * pressure

    groove = np.sin((rx_coord * 0.25 + ry_coord) * max(1.8, ry * 1.15) + np.sin(rx_coord * 5.0) * 0.55)
    if n.get("soft_oil", False):
        groove *= 0.18
    narrow = np.maximum(0.0, groove) ** 6
    pigment = 1.0 + wet * cfg['pigment_load'] * 0.72 + groove * cfg['bristle_relief'] * 0.22
    paint = col[None, None, :] * pigment[:, :, None]

    is_bokeh = (bool(n.get('bokeh', False)) or (lum >= 0.76 and aspect >= 0.75)) and not n.get('soft_oil', False)
    if is_bokeh:
        bokeh_cfg = style.get('bokeh', {'halo': 0.24, 'rim': 0.32})
        halo = np.exp(-((np.maximum(0.0, distance - 0.82) / 0.58) ** 2)) * (distance > 0.75) * bokeh_cfg['halo'] * float(n.get('opacity', 0.8))
        if np.any(halo > 0.005):
            patch[:] = patch * (1.0 - halo[:, :, None]) + col[None, None, :] * halo[:, :, None]
        rim = np.exp(-(((distance - 0.89) / 0.052) ** 2))
        light = col * 0.60 + resolve_color('ivory', style) * 0.40
        lift = narrow * 0.14 * (1.0 - 0.35 * np.minimum(1.0, distance))
        paint = paint * (1.0 - lift[:, :, None]) + light * lift[:, :, None]
        patch[:] = patch * (1.0 - a[:, :, None]) + np.clip(paint, 0, 255) * a[:, :, None]
        broken = 0.35 + 0.65 * np.maximum(0.0, np.sin(angle * 2.0 + phase))
        r_rim = rim * bokeh_cfg['rim'] * broken * float(n.get('opacity', 0.85))
        patch[:] = patch * (1.0 - r_rim[:, :, None]) + np.clip(light, 0, 255) * r_rim[:, :, None]
        if height_canvas is not None:
            height_canvas[y0:y1, x0:x1] += (a * 0.42 + rim * disc * 0.45).astype(np.float32)
    else:
        sheen_strength = 0.04 + 0.065 * lum
        light = np.minimum(255.0, col * (1.0 + sheen_strength) + 5.0 * lum)
        shade = col * (1.0 - 0.045)
        rim = np.exp(-(((distance - 0.88) / 0.055) ** 2))
        paint = paint * (1.0 - rim[:, :, None] * 0.05) + shade[None, None, :] * (rim[:, :, None] * 0.05)
        lift = narrow * 0.10 * (1.0 - 0.35 * np.minimum(1.0, distance))
        paint = paint * (1.0 - lift[:, :, None]) + light[None, None, :] * lift[:, :, None]
        patch[:] = patch * (1.0 - a[:, :, None]) + np.clip(paint, 0, 255) * a[:, :, None]
        if height_canvas is not None:
            height_canvas[y0:y1, x0:x1] += (a * (0.25 + 0.20 * groove)).astype(np.float32)


def substrate(canvas, style, rng, height_canvas=None):
    """Combine woven oil-linen relief + 3D brushstroke heightfield under gallery raking light!"""
    h, w = canvas.shape[:2]
    yy, xx = np.mgrid[:h, :w].astype(np.float32)
    cfg = style['canvas']
    p = max(3.2, cfg['period'] * w / 960.0)
    # Slightly irregular yarn spacing avoids a perfectly printed pixel grid.
    yarn = water_field((w, h), rng, max(12.0, w / 45.0))
    xx = xx + yarn * p * 0.24
    yy = yy + water_field((w, h), rng, max(14.0, w / 38.0)) * p * 0.20
    warp = np.sin(xx * math.tau / p + 0.14 * np.sin(yy * 0.11))
    weft = np.sin(yy * math.tau / (p * 0.94) + 0.12 * np.sin(xx * 0.09))
    alternating = np.sin(xx * math.pi / p) * np.sin(yy * math.pi / p)
    linen_h = (warp * 0.48 + weft * 0.36 + warp * weft * 0.24 + alternating * 0.14) * 0.13

    if height_canvas is not None:
        # Clean, crisp fine woven linen canvas texture (matching the style study!)
        dampen = np.clip(1.0 - height_canvas * 0.20, 0.65, 1.0)
        total_h = height_canvas * 0.65 + linen_h * dampen
        lit = apply_impasto_lighting(
            canvas,
            total_h,
            light_dir=(-0.44, -0.68, 0.58),
            relief_scale=1.25,
            ambient_diffuse=0.12,
            specular_strength=0.07,
            specular_shininess=24.0,
            warm_light=(255.0, 246.0, 226.0),
        )
        canvas[:] = lit + rng.normal(0, cfg['grain'] * 0.18, (h, w))[:, :, None]
    else:
        tooth = linen_h * cfg['relief'] * 3.2 + rng.normal(0, cfg['grain'], (h, w))
        canvas += tooth[:, :, None]

    # The support is a full-frame material, applied after all soft pigment
    # edges. Keep its fine weave visible in skies, shadows and colour discs.
    weave = warp * 0.50 + weft * 0.32 + warp * weft * 0.18
    weave -= weave.mean()
    grain = rng.normal(0, cfg['grain'] * 0.65, (h, w))
    strength = float(cfg.get('tooth_strength', 0.055))
    canvas[:] = np.clip(canvas * (1.0 + weave[:, :, None] * strength)
                        + (weave * 1.8 + grain)[:, :, None], 0, 255)
