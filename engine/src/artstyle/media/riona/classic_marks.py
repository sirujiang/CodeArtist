"""Engine marks implementation; profile data is supplied explicitly."""
import math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from .pigments import resolve_color, mix_stops

def water_field(size, rng, scale):
    w, h = size
    a = rng.integers(0, 256, (max(3, int(h / scale)), max(3, int(w / scale))), dtype=np.uint8)
    return np.asarray(Image.fromarray(a).resize(size, Image.Resampling.BICUBIC), dtype=float) / 255 - 0.5

def paint_node(canvas, n, style, rng):
    h, w = canvas.shape[:2]
    if n['kind'] == 'wash':
        yy, xx = np.mgrid[:h, :w]
        water = water_field((w, h), rng, 160)
        tide = water_field((w, h), rng, 430)
        position = yy / h + water * style['wash']['warp'] + tide * 0.03
        colors = mix_stops(position, n['stops'], style)
        colors *= 1 + (water * style['wash']['pigment_variation'])[:, :, None]
        pool = water_field((w, h), rng, 70)
        colors += pool[:, :, None] * 2.1
        canvas[:] = np.clip(colors, 0, 255)
        return
    if n['kind'] == 'mass':
        mask = Image.new('L', (w, h))
        d = ImageDraw.Draw(mask)
        d.polygon([(x * w, y * h) for x, y in n['points']], fill=255)
        mask = mask.filter(ImageFilter.GaussianBlur(n.get('softness', 0.012) * w))
        wet = water_field((w, h), rng, 80)
        a = np.asarray(mask, dtype=float) / 255 * n.get('opacity', 0.8) * (1 + wet * 0.17)
        col = resolve_color(n['role'], style)
        canvas[:] = canvas * (1 - a[:, :, None]) + col * a[:, :, None]
        return
    x, y = n['at']
    rx = n['radius'] * w
    ry = rx * n.get('aspect', 1)
    x *= w
    y *= h
    pad = 2.7
    x0 = max(0, int(x - rx * pad))
    x1 = min(w, int(x + rx * pad) + 1)
    y0 = max(0, int(y - ry * pad))
    y1 = min(h, int(y + ry * pad) + 1)
    if x1 <= x0 or y1 <= y0:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1]
    dx = (xx - x) / rx
    dy = (yy - y) / ry
    angle = np.arctan2(dy, dx)
    phase = rng.uniform(0, 6.28)
    distance = np.sqrt(dx * dx + dy * dy) * (1 + 0.018 * np.sin(angle * 7 + phase) + 0.012 * np.sin(angle * 13 - phase))
    patch = canvas[y0:y1, x0:x1]
    col = resolve_color(n['role'], style)
    if not n.get('rim', True):
        soft = n.get('softness', 0.3)
        disc = 1 / (1 + np.exp(np.clip((distance - 0.91) / soft, -50, 50)))
        a = disc * n.get('opacity', 0.7)
        patch[:] = patch * (1 - a[:, :, None]) + col * a[:, :, None]
        return
    cfg = style['oil_dab']
    wet = water_field((x1 - x0, y1 - y0), rng, max(4, rx * 0.27))
    edge = distance + wet * 0.035
    soft = cfg['edge_softness'] + max(0, 6 - rx) * 0.007
    disc = 1 / (1 + np.exp(np.clip((edge - 0.94) / soft, -50, 50)))
    pressure = cfg['opacity'] * (0.88 + 0.12 * min(1, n.get('opacity', 0.7) / 0.8))
    a = disc * pressure
    turn = phase * 0.35
    u = dx * math.cos(turn) + dy * math.sin(turn)
    v = -dx * math.sin(turn) + dy * math.cos(turn)
    groove = np.sin((u + 0.27 * v * v) * rx * 1.2 + np.sin(v * 8) * 0.8)
    narrow = np.maximum(0, groove) ** 7
    pigment = 1 + wet * cfg['pigment_load'] + groove * cfg['bristle_relief'] * 0.25
    paint = col[None, None, :] * pigment[:, :, None]
    rim = np.exp(-((distance - 0.88) / 0.045) ** 2)
    paint *= 1 - rim[:, :, None] * 0.13
    lift = narrow * 0.15 * (1 - 0.35 * np.minimum(1, distance))
    light = col * 0.57 + resolve_color('ivory', style) * 0.43
    paint = paint * (1 - lift[:, :, None]) + light * lift[:, :, None]
    patch[:] = patch * (1 - a[:, :, None]) + np.clip(paint, 0, 255) * a[:, :, None]
    broken = 0.35 + 0.65 * np.maximum(0, np.sin(angle * 3 + phase))
    r = rim * cfg['rim'] * broken
    patch[:] = patch * (1 - r[:, :, None]) + light * r[:, :, None]
