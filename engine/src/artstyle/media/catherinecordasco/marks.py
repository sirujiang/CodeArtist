"""Engine marks implementation; profile data is supplied explicitly."""
"""Opaque loaded flat brushes. Subject silhouettes are placement guides, not object templates."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from .pigments import resolve_color, pigment, PigmentField

def loaded_stroke(draw, x, y, length, width, angle, color, rng):
    c, s = (math.cos(angle), math.sin(angle))
    points = []
    for a, b in [(-0.5, -0.2), (-0.4, -0.47), (0.15, -0.5), (0.5, -0.3), (0.46, 0.32), (0.26, 0.48), (-0.35, 0.4)]:
        a += rng.uniform(-0.06, 0.06)
        b += rng.uniform(-0.05, 0.05)
        points.append((x + c * a * length - s * b * width, y + s * a * length + c * b * width))
    draw.polygon(points, fill=color)
    # Two bristle ridges are enough at video resolution; the old four-ridge
    # pass repeatedly repainted the same one-pixel contacts.
    for j in range(2):
        off = rng.uniform(-0.45, 0.45) * width
        delta = rng.uniform(-6, 7)
        col = tuple((max(0, min(255, int(v + delta))) for v in color))
        start = rng.uniform(-0.48, -0.25)
        end = rng.uniform(0.1, 0.48)
        draw.line([(x + c * length * start - s * off, y + s * length * start + c * off), (x + c * length * end - s * off, y + s * length * end + c * off)], fill=col, width=1)

def paint_sky(image, node, style, rng, mask, origin, xs, ys, field):
    """Cover the ground with blue before adding a quiet pass of flat bristles."""
    x0, y0 = origin
    base = resolve_color(node['role'], style)
    layer = Image.new('RGB', mask.size, base)
    draw = ImageDraw.Draw(layer)
    unit = image.width / 1200
    length, width = 35 * unit, 11 * unit
    count = int(len(xs) * 1.2 / max(1, length * width))
    for _ in range(count):
        index = rng.randrange(len(xs))
        x, y = int(xs[index]), int(ys[index])
        note = pigment(node['role'], x + x0, y + y0, style, rng, field)
        color = tuple(round(a + (b - a) * 0.24) for a, b in zip(base, note))
        loaded_stroke(draw, x, y, length * rng.uniform(0.64, 1.33),
                      width * rng.uniform(0.72, 1.28), rng.uniform(-0.47, 0.35),
                      color, rng)
    opacity = node.get('opacity', 1)
    if opacity < 1:
        mask = mask.point(lambda value: round(value * opacity))
    image.paste(layer, origin, mask)


def paint_node(image, n, style, rng):
    unit = image.width / 1200
    if n['kind'] == 'text':
        font = ImageFont.truetype(style['fonts'][n.get('font', 'display')], round(n['size'] * unit))
        bbox = font.getbbox(n['text'])
        pad = 12
        ww = bbox[2] - bbox[0] + pad * 2
        hh = bbox[3] - bbox[1] + pad * 2
        mask = Image.new('L', (ww, hh))
        ImageDraw.Draw(mask).text((pad - bbox[0], pad - bbox[1]), n['text'], font=font, fill=255)
        arr = np.array(mask, dtype=float)
        yy, xx = np.mgrid[:hh, :ww]
        load = 0.85 + 0.12 * np.sin(xx * 0.17 + yy * 0.8) ** 2
        arr *= load
        dry = Image.fromarray(arr.astype('uint8'))
        d = ImageDraw.Draw(dry)
        for j in range(int(ww * hh / 150)):
            x = rng.randrange(ww)
            y = rng.randrange(hh)
            d.line([(x, y), (x + rng.randrange(2, 6), y)], fill=rng.randrange(95, 180), width=1)
        arr = np.minimum(np.array(dry), np.array(mask))
        mask = Image.fromarray(arr).rotate(n.get('tilt', -1.2 if n.get('font', 'display') == 'display' else 0), resample=Image.Resampling.BICUBIC, expand=True)
        layer = Image.new('RGB', mask.size, resolve_color(n['role'], style))
        x, y = n['points'][0]
        image.paste(layer, (round(x - mask.width / 2), round(y - mask.height / 2)), mask)
        return
    if n['kind'] == 'path':
        d = ImageDraw.Draw(image)
        wi = n.get('width', 3) * unit
        # A continuous loaded core keeps spokes, limbs and frame tubes connected.
        d.line(n['points'], fill=resolve_color(n['role'], style),
               width=max(1, round(wi * .85)), joint='curve')
        for a, b in zip(n['points'], n['points'][1:]):
            le = math.dist(a, b)
            count = max(1, int(le / max(2, wi)))
            for i in range(count):
                f = (i + 0.5) / count
                loaded_stroke(d, a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, max(wi * 1.8, le / count * 1.6), wi, math.atan2(b[1] - a[1], b[0] - a[0]), resolve_color(n['role'], style), rng)
        return
    xs, ys = zip(*n['points'])
    pad = 8
    x0 = max(0, int(min(xs)) - pad)
    y0 = max(0, int(min(ys)) - pad)
    x1 = min(image.width, int(max(xs)) + pad + 1)
    y1 = min(image.height, int(max(ys)) + pad + 1)
    if x1 <= x0 or y1 <= y0:
        return
    mask = Image.new('L', (x1 - x0, y1 - y0))
    ImageDraw.Draw(mask).polygon([(x - x0, y - y0) for x, y in n['points']], fill=255)
    guide = np.asarray(mask)
    yy, xx = np.nonzero(guide)
    if len(xx) == 0:
        return
    field = PigmentField(image.size, rng)
    if n.get('material') == 'sky_underpaint':
        paint_sky(image, n, style, rng, mask, (x0, y0), xx, yy, field)
        return
    target = image.copy() if n.get('opacity', 1) < 1 else image
    draw = ImageDraw.Draw(target)
    if n.get('lettering',False):
        # Dense, short native loaded marks follow the glyph's local stroke width.
        # No font bitmap or final silhouette is pasted over the painting.
        import cv2
        distance=cv2.distanceTransform((guide>0).astype('uint8'),cv2.DIST_L2,5)
        for y in range(guide.shape[0]):
            row=np.flatnonzero(guide[y])
            if not len(row):continue
            for run in np.split(row,np.flatnonzero(np.diff(row)>1)+1):
                for index,x in enumerate(run):
                    radius=float(distance[y,x])
                    if index%2 and radius>1.4:continue
                    le=max(.65,min(3.2, (radius-.55)*1.1))
                    wi=max(.65,min(2.1, (radius-.55)*.85))
                    col=pigment(n['role'],x+x0,y+y0,style,rng,field)
                    loaded_stroke(draw,x+x0+.5,y+y0+.5,le,wi,n.get('angle',-.3),col,rng)
        if target is not image:image.paste(Image.blend(image,target,n['opacity']))
        return
    # Lay opaque body paint before bristles: random stamps alone leave holes
    # through small forms and disconnect the silhouette at narrow junctions.
    draw.polygon(n['points'], fill=resolve_color(n['role'], style))
    le = n.get('length', style['brush_length']) * unit
    wi = n.get('width', style['brush_width']) * unit
    wi = min(wi, max(1.5, min(x1 - x0, y1 - y0) * 0.14))
    le = min(le, max(3, max(x1 - x0, y1 - y0) * 0.3))
    # The opaque body pass already guarantees complete silhouettes.  These
    # two passes only need to articulate loaded-brush direction, not cover
    # every pixel several times.
    for scale, cover in [(1.0, 1.45), (.65, .75)]:
        count = int(len(xx) * cover / max(1, le * wi * scale * scale))
        for i in range(count):
            k = rng.randrange(len(xx))
            x = int(xx[k])
            y = int(yy[k])
            angle = n.get('angle', -0.3) + rng.uniform(-0.18, 0.18)
            ll = le * scale * rng.uniform(0.65, 1.3)
            ww = wi * scale * rng.uniform(0.6, 1.2)
            dx = math.cos(angle) * ll * 0.45
            dy = math.sin(angle) * ll * 0.45
            for _ in range(4):
                a, b = (int(x - dx), int(y - dy))
                c, d = (int(x + dx), int(y + dy))
                px = -math.sin(angle) * ww * 0.55
                py = math.cos(angle) * ww * 0.55
                probes = [(a, b), (c, d), (int(x + px), int(y + py)), (int(x - px), int(y - py))]
                if all((0 <= qx < mask.width and 0 <= qy < mask.height and guide[qy, qx] for qx, qy in probes)):
                    break
                dx *= 0.55
                dy *= 0.55
                ww *= 0.6
                ll *= 0.55
            loaded_stroke(draw, x + x0, y + y0, ll, ww, angle, pigment(n['role'], x + x0, y + y0, style, rng, field), rng)
    for i in range(n.get('detail', 0)):
        k = rng.randrange(len(xx))
        x = int(xx[k])
        y = int(yy[k])
        col = pigment(n['role'], x + x0, y + y0, style, rng, field)
        loaded_stroke(draw, x + x0, y + y0, rng.uniform(3, 8) * unit, rng.uniform(1, 3) * unit, n.get('angle', 1.3) + rng.uniform(-0.4, 0.4), col, rng)
    if target is not image:
        image.paste(Image.blend(image, target, n['opacity']))
