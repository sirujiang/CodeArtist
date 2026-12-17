"""Native tache medium for Cezanne.

A mark is a loaded flat brush: a short, slightly tapered parallelogram of one
colour note, with bristle grooves and a thin paint ridge.  Colour is chosen per
mark from the modulated field, then pushed warm/cool or toward a complementary
accent.  The silhouette guides placement; brush pixels are never clipped to it.
"""
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

from .geometry import surface_frame
from .pigments import resolve_color, shade_field


WARM_ROLES = {'brown', 'ochre', 'orange', 'red', 'yellow', 'breadshadow', 'breadmid',
              'breadlight', 'fruitshadow', 'fruitmid', 'fruitlight', 'crust', 'crumb',
              'toast', 'toastmark', 'pore', 'cheese', 'tomato', 'tomatolight', 'seed',
              'terracotta', 'wooddark', 'woodlight', 'golden', 'umber', 'reddeep',
              'rose', 'pinklight'}
GREEN_ROLES = {'green', 'lettuce', 'leaflight', 'deepgreen'}
COOL_ROLES = {'paper', 'teal', 'blue', 'lavender', 'coolcloth', 'midcloth', 'litcloth',
              'white', 'paleblue', 'coolgrey', 'metallight', 'metalblue', 'potshadow',
              'potmid', 'potlight', 'navy', 'violetgrey', 'sage', 'bluegreen'}

MATERIAL = {
    'paint':  dict(width=1.55, length=3.60, step=1.15, angle=0.22, pos=0.55,
                   alpha=234, accent=0.06, accent_pass=0.12, gap=0.18, blur=0.22, under=0.96),
    'cloth':  dict(width=1.50, length=4.00, step=1.20, angle=0.17, pos=0.50,
                   alpha=204, accent=0.05, accent_pass=0.10, gap=0.22, blur=0.24, under=0.95),
    'flower': dict(width=1.00, length=1.80, step=0.95, angle=0.65, pos=0.60,
                   alpha=232, accent=0.09, accent_pass=0.22, gap=0.14, blur=0.14, under=0.96),
    'leaf':   dict(width=1.20, length=3.20, step=1.00, angle=0.30, pos=0.55,
                   alpha=228, accent=0.06, accent_pass=0.14, gap=0.16, blur=0.18, under=0.95),
    'metal':  dict(width=1.10, length=4.00, step=1.00, angle=0.035, pos=0.28,
                   alpha=236, accent=0.04, accent_pass=0.12, gap=0.12, blur=0.14, under=0.96),
    'glass':  dict(width=1.08, length=3.80, step=1.00, angle=0.05, pos=0.30,
                   alpha=230, accent=0.05, accent_pass=0.14, gap=0.12, blur=0.14, under=0.96),
    'wood':   dict(width=1.20, length=5.00, step=1.05, angle=0.035, pos=0.28,
                   alpha=220, accent=0.05, accent_pass=0.10, gap=0.16, blur=0.20, under=0.95),
    'pot':    dict(width=1.20, length=3.40, step=1.00, angle=0.10, pos=0.36,
                   alpha=228, accent=0.06, accent_pass=0.12, gap=0.14, blur=0.18, under=0.96),
    'detail': dict(width=0.80, length=1.60, step=0.80, angle=0.42, pos=0.55,
                   alpha=240, accent=0.03, accent_pass=0.08, gap=0.10, blur=0.10, under=0.97),
    'wall':   dict(width=1.60, length=4.20, step=1.20, angle=0.22, pos=0.52,
                   alpha=204, accent=0.05, accent_pass=0.08, gap=0.20, blur=0.24, under=0.95),
}


def _rgba(color, alpha):
    # Three finite pigment channels: avoid allocating two NumPy arrays per
    # brush hair. Truncation followed by saturation matches clip(...).astype(int).
    r, g, b = int(color[0]), int(color[1]), int(color[2])
    return (0 if r < 0 else 255 if r > 255 else r,
            0 if g < 0 else 255 if g > 255 else g,
            0 if b < 0 else 255 if b > 255 else b,
            int(max(0, min(255, alpha))))


def _note_color(base, style, role, rng, accent=0.10, lift=0.0):
    """One colour note: value, warm/cool bias, and an occasional accent patch."""
    c = np.asarray(base, dtype=np.float32)
    c = c * (0.94 + 0.12 * rng.random()) + lift
    warm = rng.uniform(-1.0, 1.0)
    c += np.array([warm * 5.0, warm * 0.8, -warm * 4.6], dtype=np.float32)
    if rng.random() < accent:
        keys = style.get('accent_families', {}).get(role)
        if keys:
            ac = resolve_color(keys[rng.randrange(len(keys))], style)
            ac = ac * ((float(np.mean(c)) + 1.0) / (float(np.mean(ac)) + 1.0))
            c = c * 0.72 + ac * 0.28
    return np.clip(c, 0, 255)


def tache(draw, cx, cy, angle, length, width, color, alpha, rng):
    """A loaded flat-brush mark: tapered body, bristle grooves, paint ridge."""
    length = max(1.5, float(length))
    width = max(1.2, float(width))
    ux, uy = math.cos(angle), math.sin(angle)
    nx, ny = -uy, ux
    hl, hw = length * 0.5, width * 0.5

    l0 = hl * (0.90 + 0.12 * rng.random())
    l1 = hl * (0.90 + 0.12 * rng.random())
    w0 = hw * (0.80 + 0.22 * rng.random())
    w1 = hw * (0.80 + 0.22 * rng.random())

    a = (cx - ux * l0 + nx * w0, cy - uy * l0 + ny * w0)
    b = (cx - ux * l0 - nx * w0, cy - uy * l0 - ny * w0)
    c = (cx + ux * l1 - nx * w1, cy + uy * l1 - ny * w1)
    d = (cx + ux * l1 + nx * w1, cy + uy * l1 + ny * w1)
    draw.polygon([a, b, c, d], fill=_rgba(color, alpha))

    # Bristle grooves: a few darker/lighter hairs running with the stroke.
    if width >= 5.0 and length >= 8.0:
        hairs = max(2, min(4, int(width / 4.0)))
        for h in range(hairs):
            off = ((h + 0.5) / hairs - 0.5) * width * 0.78
            shade = color * (0.94 + 0.12 * rng.random())
            aa = (cx - ux * l0 * 0.86 + nx * (off), cy - uy * l0 * 0.86 + ny * (off))
            bb = (cx + ux * l1 * 0.86 + nx * (off), cy + uy * l1 * 0.86 + ny * (off))
            draw.line([aa, bb], fill=_rgba(shade, alpha * (0.10 + 0.10 * rng.random())),
                      width=max(1, int(width * 0.055)))

    # Paint ridge: a thin lit edge and a slightly darker underside.
    if width >= 5.0:
        side_a = [(cx - ux * l0 + nx * w0, cy - uy * l0 + ny * w0),
                  (cx + ux * l1 + nx * w1, cy + uy * l1 + ny * w1)]
        side_b = [(cx - ux * l0 - nx * w0, cy - uy * l0 - ny * w0),
                  (cx + ux * l1 - nx * w1, cy + uy * l1 - ny * w1)]
        top, bottom = (side_a, side_b) if side_a[0][1] <= side_b[0][1] else (side_b, side_a)
        draw.line(top, fill=_rgba(color * 1.04 + 2.0, alpha * 0.16), width=1)
        draw.line(bottom, fill=_rgba(color * 0.96, alpha * 0.12), width=1)


def draw_path(image, points, color, width, style, rng, opacity=1,
              role='dark', material='detail', brush_size=None, continuous=False):
    """A line is a chain of little taches, not a chain of flat vector dots."""
    if len(points) < 2:
        return
    draw = ImageDraw.Draw(image, 'RGBA')
    width = max(1.6, float(width))
    if continuous:
        draw.line(points, fill=_rgba(color,255*opacity), width=max(1,round(width)), joint='curve')
    step = max(2.0, width * 1.10)
    dist = 0.0
    phase = rng.random() * 6.28
    var = float(style.get('line_variation', 0.18))
    base_note = np.asarray(color, dtype=np.float32)
    for a, b in zip(points, points[1:]):
        seg = math.dist(a, b)
        if seg <= 0:
            continue
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        count = max(1, int(seg / step))
        for i in range(count):
            t = (i + 0.5) / count
            x = a[0] + (b[0] - a[0]) * t
            y = a[1] + (b[1] - a[1]) * t
            pressure = 1.0 + var * math.sin((dist + t * seg) / 31.0 + phase)
            l = max(2.0, width * (1.55 + 0.85 * rng.random()))
            w = max(1.2, width * (0.78 + 0.30 * rng.random()) * pressure)
            note = _note_color(base_note, style, role, rng, accent=0.06)
            tache(draw, x, y, ang + rng.uniform(-0.08, 0.08), l, w, note,
                  int(232 * opacity), rng)
        dist += seg


def paint_node(image, n, style, seed):
    rng = random.Random(seed)
    kind = n['kind']
    col = resolve_color(n['role'], style)
    if kind == 'text':
        fs = max(8, round(n.get('size', 0.03) * image.height))
        font = ImageFont.truetype(style['fonts'].get(n.get('font', 'display'), style['fonts']['display']), fs)
        while font.getlength(n['text']) > n.get('max_width', 0.9) * image.width and fs > 8:
            fs -= 1
            font = ImageFont.truetype(style['fonts'].get(n.get('font', 'display'), style['fonts']['display']), fs)
        ImageDraw.Draw(image).text(n['at'], n['text'], font=font,
                                   fill=tuple(col.astype(int)), anchor=n.get('anchor', 'la'))
        return

    if kind == 'path':
        draw_path(image, n['points'], col, n['width_px'], style, rng,
                  n.get('opacity', 1), role=n['role'],
                  material=n.get('material', 'detail'), brush_size=n.get('brush_size'), continuous=n.get('_semantic_routed',False))
        return

    if kind == 'ellipse':
        b = n['box']
    else:
        xx, yy = zip(*n['points'])
        b = [min(xx), min(yy), max(xx), max(yy)]
    base = max(3.0, float(n.get('brush_size', 10)) * image.width / 1400.0)
    pad = int(max(6, base * 3.0))
    x0 = max(0, int(b[0]) - pad)
    y0 = max(0, int(b[1]) - pad)
    x1 = min(image.width, int(b[2]) + pad)
    y1 = min(image.height, int(b[3]) + pad)
    if x1 <= x0 or y1 <= y0:
        return
    mask = Image.new('L', (x1 - x0, y1 - y0))
    d = ImageDraw.Draw(mask)
    if kind == 'ellipse':
        d.ellipse((b[0] - x0, b[1] - y0, b[2] - x0, b[3] - y0), fill=255)
    else:
        d.polygon([(x - x0, y - y0) for x, y in n['points']], fill=255)

    node = dict(n, _origin=(x0, y0), _canvas=image.size)
    layer = Image.fromarray(shade_field(mask.size, n['role'], style, seed, node))
    opacity = n.get('opacity', 1)
    if opacity < 1:
        overlay = image.copy()
        paint_strokes(overlay, layer, mask, (x0, y0), dict(node, opacity=1), style, rng)
        image.paste(Image.blend(image, overlay, opacity))
    else:
        paint_strokes(image, layer, mask, (x0, y0), node, style, rng)


def paint_strokes(canvas, target, placement, origin, node, style, rng):
    """Underpainting, body taches and sparse accents; colour is chosen per mark."""
    w, h = target.size
    src = np.asarray(target)
    ox, oy = origin
    unit = canvas.width / 1400.0
    base = max(3.0, float(node.get('brush_size', 10)) * unit)
    material = str(node.get('material', 'paint'))
    if node.get('_semantic_routed'):
        minor = min(w, h)
        if material == 'detail' or minor < 36:
            cap = canvas.width / 440.0
            base = max(0.85, min(base, minor * 0.09, cap))
        elif minor < 68:
            cap = canvas.width / 280.0
            base = max(1.2, min(base, minor * 0.11, cap))
        else:
            cap = canvas.width / 175.0
            base = max(1.6, min(base, minor * 0.14, cap))
    p = MATERIAL.get(material, MATERIAL['paint'])
    role = node.get('role', 'paint')
    opacity = float(node.get('opacity', 1))
    quiet = role in ('paper', 'teal', 'lavender', 'midcloth', 'litcloth', 'coolcloth',
                     'white', 'cream', 'paleblue', 'sage', 'coolgrey')
    accent = p['accent'] * (0.30 if quiet else 1.0)
    accent_pass = p['accent_pass'] * (0.45 if quiet else 1.0)
    shadow_key = ('umber' if role in WARM_ROLES else
                  'deepgreen' if role in GREEN_ROLES else
                  'bluegreen' if role in COOL_ROLES else 'dark')
    shadow_col = resolve_color(shadow_key, style) if shadow_key in style['palette'] else None

    # A modulated underpainting.  It is deliberately a little translucent and
    # slightly feathered, so it reads as ground/body paint under the taches.
    soft = placement.filter(ImageFilter.GaussianBlur(max(0.5, base * p['blur'])))
    if node.get('_semantic_routed'):
        from PIL import ImageChops
        soft=ImageChops.lighter(soft,placement)
    soft = soft.point(lambda v: int(v * p['under']))
    canvas.paste(target, (ox, oy), soft)

    draw = ImageDraw.Draw(canvas, 'RGBA')
    nx, ny, nz, flow = surface_frame(target.size, node)
    # Group nearby taches into planes in object space. Keep the gesture
    # continuous under translation and leave lettering and tiny shapes alone.
    strength = min(1., max(0., (min(w, h)/canvas.width - .028)/.037))
    structured = strength and node.get('_semantic_routed') and not node.get('_edge_detail')
    if structured:
        u = np.linspace(-1, 1, w, dtype=np.float32)[None, :]
        v = np.linspace(-1, 1, h, dtype=np.float32)[:, None]
        phase = np.sin(5*u + 3*v) + .55*np.sin(11*v - 4*u)
        if node.get('form', {}).get('kind') == 'plane':
            flow = flow + .53*phase*strength
        # Group adjacent notes, with occlusion on the receding side.
        relief = np.clip(-.68*nx - .72*ny, -1, 1)
        facet = np.round((.48*phase + relief)*3)/3
        variation = (facet[..., None]*np.array([20, 15, 6], np.float32)
                     + np.minimum(relief, 0)[..., None]*22)
        src = np.clip(src.astype(np.float32) + strength*variation, 0, 255)
    inside = np.asarray(placement) >= 128
    grow = int(max(3, base * 0.80)) // 2 * 2 + 1
    near = np.asarray(placement.filter(ImageFilter.MaxFilter(grow))) >= 128

    # Video preview mode trades some micro-tache density for substantially
    # faster continuous animation while preserving the authored silhouettes.
    fast_video = bool(style.get('_fast_video', False))

    # Body pass: one colour note per mark.
    step = max(2.0, base * p['step']) * (1.35 if fast_video else 1.0)
    rows = int(h / step) + 2
    cols = int(w / step) + 2
    for row in range(rows):
        for col in range(cols):
            x = (col + 0.35 + 0.5 * (row % 2)) * step + (rng.random() - 0.5) * step * p['pos']
            y = (row + 0.42) * step + (rng.random() - 0.5) * step * p['pos']
            xi = int(round(x))
            yi = int(round(y))
            if xi < 0 or yi < 0 or xi >= w or yi >= h:
                continue
            is_in = bool(inside[yi, xi])
            if not is_in:
                if not bool(near[yi, xi]) or rng.random() > 0.36:
                    continue
            elif rng.random() < p['gap']:
                continue

            note_role = role
            note_base = src[yi, xi].astype(np.float32)
            if material == 'flower' and role in ('yellow', 'cream', 'white', 'orange'):
                note_role = 'rose' if rng.random() < 0.56 else 'pinklight'
                note_base = resolve_color(note_role, style)
            elif material == 'metal' and rng.random() < 0.07:
                note_role = 'metallight' if rng.random() < 0.5 else 'metalblue'
                note_base = resolve_color(note_role, style)
            note = _note_color(note_base, style, note_role, rng, accent=accent)
            # Cézanne warm-to-cool color modulation across the 3D surface plane:
            # upper-left lit planes shift subtly warm (ochre/naples lift), lower-right
            # shadow planes shift subtly cool (slate/umber) — turning form with hue!
            plane_light = float(-nx[yi, xi] * 0.65 - ny[yi, xi] * 0.75)
            if abs(plane_light) > 0.08:
                if plane_light > 0:
                    note = np.clip(note + np.array([plane_light * 10.0, plane_light * 6.0, -plane_light * 4.0], dtype=np.float32), 0, 255)
                else:
                    cool = -plane_light
                    note = np.clip(note + np.array([-cool * 8.0, -cool * 2.0, cool * 7.0], dtype=np.float32), 0, 255)
            if (not is_in and shadow_col is not None and (x > w * 0.45 or y > h * 0.45)
                    and rng.random() < 0.72):
                note = note * 0.48 + shadow_col * 0.52
            length = base * p['length'] * (0.78 + 0.44 * rng.random())
            width = base * p['width'] * (0.78 + 0.36 * rng.random())
            if structured:
                length *= 1 + .38*strength
                width *= 1 + .18*strength
            if not is_in:
                length *= 0.68
                width *= 0.58
            angle = (float(flow[yi, xi])
                     + 0.22 * math.sin(x * 0.013 + y * 0.021 + xi * 0.0007)
                     + rng.uniform(-p['angle'], p['angle']))
            if material == 'wood':
                angle = rng.uniform(-0.09, 0.09)
            elif material == 'metal':
                angle = math.pi / 2.0 + rng.uniform(-0.12, 0.12)
            elif material == 'flower':
                angle = rng.uniform(0.0, math.pi)
            alpha = int(p['alpha'] * (1.0 if is_in else 0.72) * opacity)
            tache(draw, x + ox, y + oy, angle, length, width, note, alpha, rng)

    # Sparse accents: a brighter/other-temperature note, mostly near highlights.
    step2 = max(3.0, step * (2.35 if fast_video else 1.85))
    for row in range(int(h / step2) + 2):
        for col in range(int(w / step2) + 2):
            if rng.random() > accent_pass * (0.55 if fast_video else 1.0):
                continue
            x = (col + 0.3 + 0.5 * (row % 2)) * step2 + (rng.random() - 0.5) * step2 * 0.7
            y = (row + 0.4) * step2 + (rng.random() - 0.5) * step2 * 0.7
            xi = int(round(x))
            yi = int(round(y))
            if xi < 0 or yi < 0 or xi >= w or yi >= h:
                continue
            if not bool(inside[yi, xi]) and not bool(near[yi, xi]):
                continue
            sx = min(w - 1, max(0, xi - int(base * 0.55)))
            sy = min(h - 1, max(0, yi - int(base * 0.55)))
            note = _note_color(src[sy, sx].astype(np.float32) * 1.04, style, role, rng,
                               accent=min(0.22, accent * 1.5), lift=1.0)
            angle = (float(flow[yi, xi])
                     + 0.22 * math.sin(x * 0.013 + y * 0.021 + xi * 0.0007)
                     + rng.uniform(-0.5, 0.5))
            tache(draw, x + ox, y + oy, angle,
                  base * p['length'] * 0.58, base * p['width'] * 0.55,
                  note, int(216 * opacity), rng)
