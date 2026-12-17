"""Engine marks implementation; profile data is supplied explicitly."""
"""Separate loaded paint dabs; marks form the surfaces, not a final mosaic filter."""
import math
import numpy as np
import cv2
from PIL import Image, ImageDraw
from .geometry import local_guide
from .pigments import resolve_color, pigment_at
from ..region_support import stable_marks

def loaded_dab(image, x, y, length, width, angle, color, rng, alpha=255):
    c, s = (math.cos(angle), math.sin(angle))
    pts = []
    # Rounded asymmetric paint contacts; no repeated rectangular shoulders.
    phase=rng.uniform(0,math.tau)
    taper=rng.uniform(-.2,.2)
    samples=12 if getattr(rng,'fast_video',False) else 24
    for j in range(samples):
        a=j*math.tau/samples
        co,si=math.cos(a),math.sin(a)
        rr=1+.055*math.sin(a*3+phase)+rng.uniform(-.025,.025)
        xx=co*length*.5*rr
        yy=si*width*.5*rr*(1+taper*co)
        pts.append((x+c*xx-s*yy,y+s*xx+c*yy))
    d=ImageDraw.Draw(image,'RGBA')
    d.polygon(pts,fill=tuple(color)+(alpha,))


def paint_region(image, node, style, rng):
    guide = local_guide(node['points'], image.size)
    if guide is None:
        return
    (x0, y0), m = guide
    ys, xs = np.nonzero(np.asarray(m))
    if not len(xs):
        return
    scale = image.width / 1440
    if node.get('surface') == 'atmosphere' or (node['role'] == 'sky' and 'surface' not in node):
        # Continuous pigment variation for air, without rectangular loaded dabs.
        yy, xx = np.mgrid[:m.height, :m.width]
        v = yy / max(1, m.height - 1)
        a = np.array(resolve_color(node['role'], style), dtype=float)
        b = np.array(resolve_color(node.get('horizon', 'paleCyan' if node['role'] == 'sky' else node['role']), style), dtype=float)
        blend = v * v * (3 - 2 * v)
        grain = np.random.default_rng(rng.getrandbits(64)).normal(0, .35, v.shape)
        haze = .6 * np.sin((xx + x0) / (190 * scale) + v * 3)
        rgb = a + (b - a) * blend[..., None] + (grain + haze)[..., None]
        if node.get('clouds', False):
            # Broad overlapping vapor masses, with a soft broken lower edge.
            u = xx / max(1, m.width - 1)
            cloud = np.zeros_like(v, dtype=float)
            groups = [(.15, .28, .20, .115), (.48, .13, .18, .08),
                      (.86, .38, .24, .13), (.39, .74, .30, .045)]
            for cx, cy, rx, ry in groups:
                mass = np.zeros_like(v, dtype=float)
                for dx, dy, size in [(-.54,.15,.65),(-.22,-.12,.83),(.12,-.25,.78),(.49,.10,.60)]:
                    d = ((u-cx-dx*rx)/(rx*size))**2 + ((v-cy-dy*ry)/(ry*size))**2
                    mass += np.exp(-d*2.5)
                ripple = .045*np.sin(u*67+v*19) + .025*np.sin(u*139-v*43)
                density = np.clip((mass + ripple - .12) / 1.1, 0, 1)
                density = density*density*(3-2*density)
                cloud = np.maximum(cloud, density*.72)
            cloud_rgb = np.array([232., 242., 231.])
            rgb = rgb*(1-cloud[...,None]) + cloud_rgb*cloud[...,None]
        image.paste(Image.fromarray(np.uint8(np.clip(rgb, 0, 255))), (x0, y0), m)
        return
    le, wi = style['brushes'][node.get('brush', 'water')]
    # Shared material policy: opaque objects use the approved fine loaded marks;
    # water keeps broad broken color. Explicit authored dimensions still win.
    if node['role'] not in ('water', 'turquoise', 'cyan', 'paleCyan', 'lightBlue'):
        le, wi = 2.5, 1.5
    le = max(1.5, node.get('length', le) * scale)
    wi = max(1.0, node.get('width', wi) * scale)
    # Establish the opaque local pigment first.  Previously the renderer tried
    # to manufacture coverage entirely from sub-pixel dabs, which repainted
    # large regions several times and dominated every video frame.
    base_mask = m
    alpha = node.get('alpha', 255)
    if alpha < 255:
        base_mask = m.point(lambda value: round(value * alpha / 255))
    image.paste(resolve_color(node['role'], style), (x0, y0, x0 + m.width, y0 + m.height), base_mask)
    # Distance to the geometric edge controls the footprint, not a final crop.
    # Pad explicitly: a rectangular guide can otherwise contain no zero pixels.
    occupancy = (np.asarray(m) > 0).astype(np.uint8)
    distance = cv2.distanceTransform(np.pad(occupancy, 1), cv2.DIST_L2, 5)[1:-1, 1:-1]
    seed = rng.getrandbits(64)
    fast=bool(style.get('_fast_video',False))
    rng.fast_video=fast
    passes=[(2.5,.45),(1,.18)]
    for p, (mult, coverage) in enumerate(passes):
        count = max(1, int(len(xs) / max(1, le * wi * mult * mult) * coverage)) if coverage > 0 else 0
        marks = list(stable_marks(xs, ys, m.width, m.height, count, seed, p,
                                  grid=min(48, m.width, m.height)))
        # Sparse grid occupancy must not erase a small eye or reflected light.
        if count and not marks:
            k = len(xs) // 2
            marks = [(float(xs[k]), float(ys[k]), rng)]
        for x, y, mrng in marks:
            mrng.fast_video=fast
            inset = float(distance[min(m.height - 1, max(0, int(y))), min(m.width - 1, max(0, int(x)))])
            x += x0
            y += y0
            ll = le * mult * mrng.uniform(0.55, 1.65)
            ww = wi * mult * mrng.uniform(0.45, 1.3)
            if node.get('brush') == 'water' or node['role'] in ('water','turquoise','cyan'):
                # Horizontal gestures vary in scale and aspect; avoid a tile field.
                ll *= mrng.uniform(1.15, 1.9)
                ww *= mrng.uniform(.35, .65)
            # Preserve painterly overlap of roughly one pixel at the contour.
            # The 1.1 radius jitter in loaded_dab is included in this bound.
            radius = .55 * math.hypot(ll, ww)
            edge_scale = min(1.0, (inset + .5 * scale) / max(radius, .001)) if node.get('edge_control', True) else 1.0
            ll *= edge_scale
            ww *= edge_scale
            angle = node.get('angle', 0) + mrng.uniform(-0.35, 0.35)
            col = pigment_at(node['role'], x, y, style, mrng, ((x - x0) / m.width, (y - y0) / m.height))
            loaded_dab(image, x, y, ll, ww, angle, col, mrng, node.get('alpha', 255))

def drag_mark(image, node, style, rng):
    width = node.get('width', 5) * image.width / 1440
    color = resolve_color(node['role'], style)
    for a, b in zip(node['points'], node['points'][1:]):
        dx, dy = (b[0] - a[0], b[1] - a[1])
        dist = math.hypot(dx, dy)
        angle = math.atan2(dy, dx)
        fast=bool(style.get('_fast_video',False)); rng.fast_video=fast
        steps = max(1, int(dist / max(1, width * (1.0 if fast else 0.5))))
        for j in range(steps):
            t = j / steps
            pressure = 0.85 + 0.15 * math.sin(a[0] * 0.03 + a[1] * 0.02 + t * 2)
            loaded_dab(image, a[0] + dx * t, a[1] + dy * t, max(3, width * 0.9), max(1, width * pressure), angle, color, rng, node.get('alpha', 255))

def sparkle_field(image, node, style, rng):
    guide = local_guide(node['points'], image.size)
    if guide is None:
        return
    (x0, y0), m = guide
    ys, xs = np.nonzero(np.asarray(m))
    scale = image.width / 1440
    if not len(xs):
        return
    seed = rng.getrandbits(64)
    fast=bool(style.get('_fast_video',False)); rng.fast_video=fast
    count=node.get('count',150); count=max(1,count//2) if fast else count
    for x, y, mrng in stable_marks(xs, ys, m.width, m.height, count, seed, 0, grid=64):
        mrng.fast_video=fast
        x += x0
        y += y0
        density = 0.52 + 0.24 * math.sin(x / 81 - y / 138) + 0.24 * math.sin(y / 67 + x / 129)
        if mrng.random() > density:
            continue
        phase = node.get('phase', 0)
        x += math.sin(phase * 6 + y * 0.018) * 4 * scale
        y += math.sin(phase * 4 + x * 0.009) * 1.5 * scale
        r = node.get('mark_size', 5) * scale * mrng.uniform(0.45, 1.3) * (0.65 + 0.35 * math.cos(phase * 8 + x * 0.04 + y * 0.03) if 'phase' in node else 1)
        loaded_dab(image, x, y, r * 1.8, r * 1.4, mrng.uniform(-0.2, 0.2), resolve_color(node.get('shoulder', 'paleCyan'), style), mrng, 190)
        loaded_dab(image, x + 0.3, y - 0.3, r, r * 0.85, mrng.uniform(-0.3, 0.3), resolve_color(node['role'], style), mrng, 245)

def _light_field(u, v, phase, sin):
    """Sample the same field for individual dabs and the underlying wash."""
    return (.48*sin(12*u + 5*v + phase)
            + .32*sin(21*v - 7*u - phase)
            + .20*sin(45*u + 34*v + phase))


def paint_reflections(image, node, style, reflection, rng):
    """Place native coloured shoulders and white cores inside a semantic surface."""
    guide = local_guide(node['points'], image.size)
    if guide is None:
        return
    origin, mask = guide
    area = np.count_nonzero(np.asarray(mask))
    if area < max(16, reflection.get('min_area', 0) * image.width * image.height):
        return
    from PIL import ImageFilter
    # A style-wide painted light field: large coloured contacts, smaller white
    # accents. Local coordinates keep the clusters attached to moving objects.
    ys, xs = np.nonzero(np.asarray(mask))
    count = max(4, round(area / (image.width * image.height) * reflection['density']))
    scale = image.width / 1440
    layer = Image.new('RGBA', mask.size)
    core = Image.new('RGBA', mask.size)
    colours = reflection.get('colours', [reflection['shoulder']])
    seed = rng.getrandbits(64)
    # Broken light collects in groups with quiet passages between them.
    # The field belongs to the surface, independent of the camera position.
    phase = (seed % 65536) * math.tau / 65536
    for x, y, mrng in stable_marks(xs, ys, mask.width, mask.height, count, seed, grid=64):
        u, v = x / max(1, mask.width), y / max(1, mask.height)
        field = _light_field(u, v, phase, math.sin)
        cluster = min(1., max(.04, .52 + .87*field))
        if mrng.random() > cluster:
            continue
        radius = max(.6, reflection['mark_size'] * scale
                     * (.24 + .87*mrng.random()**2) * (.76 + .32*cluster))
        colour = resolve_color(mrng.choice(colours), style)
        loaded_dab(layer, x, y, radius * 1.8, radius * 1.3,
                   mrng.uniform(-.4,.4), colour, mrng, 215)
        if mrng.random() < reflection.get('white_fraction', .32) * (.25 + 1.35*cluster):
            loaded_dab(core, x, y, radius * .75, radius * .65,
                       mrng.uniform(-.4,.4), resolve_color(reflection['core'], style), mrng, 250)
    # A narrow colour shoulder keeps the paint edge legible; white contacts
    # remain sharp. The underlying scene and object silhouette are never blurred.
    layer = layer.convert('RGBa').filter(ImageFilter.GaussianBlur(max(.08, scale * .35))).convert('RGBA')
    layer = Image.alpha_composite(layer, core)
    alpha = node.get('alpha', 255)
    if alpha < 255:
        mask = mask.point(lambda value: round(value * alpha / 255))
    x, y = origin
    from PIL import ImageChops
    # Sink quiet passages into a cool ground so the clusters have value
    # contrast even on pale surfaces. Keep the glaze inside the opacity mask.
    if reflection.get('glaze'):
        yy, xx = np.ogrid[:mask.height, :mask.width]
        u, v = xx / mask.width, yy / mask.height
        field = _light_field(u, v, phase, np.sin)
        wash = np.clip(.23 - .32*field, .02, .48)
        veil = Image.fromarray(np.uint8(wash*np.asarray(mask)))
        pigment = tuple(resolve_color(reflection['glaze'], style))
        image.paste(pigment, (x, y, x+mask.width, y+mask.height), veil)
    alpha_mask = ImageChops.multiply(layer.getchannel('A'), mask)
    image.paste(layer.convert('RGB'), origin, alpha_mask)


def paint_node(image, node, style, rng):
    if node['kind'] == 'region':
        paint_region(image, node, style, rng)
    elif node['kind'] == 'path':
        drag_mark(image, node, style, rng)
    else:
        sparkle_field(image, node, style, rng)
