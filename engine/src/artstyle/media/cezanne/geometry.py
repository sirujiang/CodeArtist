"""Engine geometry implementation; profile data is supplied explicitly."""
"""Validate normalized geometry, preserve drawing order, and apply coherent contour character."""
import math

import numpy as np


def validate_scene(scene):
    if scene.get('schema') != 'art.scene.v2':
        raise ValueError('Expected art.scene.v2')
    ids = []
    for n in scene['nodes']:
        ids.append(n['id'])
        if n['kind'] not in ('polygon', 'ellipse', 'path', 'text'):
            raise ValueError(n['kind'])
        if not n.get('role'):
            raise ValueError('Missing pigment role')
        for p in n.get('points', []):
            if any((not math.isfinite(v) for v in p)):
                raise ValueError('Nonfinite geometry')
    if len(ids) != len(set(ids)):
        raise ValueError('Duplicate IDs')


def contour(points, strength):
    out = []
    for a, b in zip(points, points[1:]):
        for j in range(max(1, int(math.dist(a, b) / 5))):
            t = j / max(1, int(math.dist(a, b) / 5))
            x = a[0] + t * (b[0] - a[0])
            y = a[1] + t * (b[1] - a[1])
            out.append((x + strength * math.sin(y * 0.028 + x * 0.013),
                        y + strength * math.sin(x * 0.024 - y * 0.019)))
    return out + [points[-1]]


def build_layout(scene, size, style):
    validate_scene(scene)
    w, h = size
    out = []
    for n in sorted(scene['nodes'], key=lambda n: n.get('z', 0)):
        q = dict(n)
        if 'points' in n:
            p = [(x * w, y * h) for x, y in n['points']]
            if n['kind'] == 'polygon':
                p = p + [p[0]]
            q['points'] = contour(p, style['contour'] * w / 1000)
        if 'box' in n:
            q['box'] = [n['box'][0] * w, n['box'][1] * h, n['box'][2] * w, n['box'][3] * h]
        if 'at' in n:
            q['at'] = (n['at'][0] * w, n['at'][1] * h)
        q['width_px'] = max(1, n.get('width', 0.002) * min(size))
        out.append(q)
    return out


def _polygon_area(points):
    p = np.asarray(points, dtype=np.float64)
    if len(p) < 3:
        return 0.0
    return abs(np.sum(p[:, 0] * np.roll(p[:, 1], -1) - p[:, 1] * np.roll(p[:, 0], -1))) * 0.5


def infer_form(node):
    """Infer a shallow 3-D form from the call's own silhouette.

    This is intentionally coarse: it only decides which normal field is useful.
    Cezanne's volume still comes from the colour notes laid over it.
    """
    if node.get('kind') == 'ellipse' and node.get('box'):
        b = node['box']
        if (b[2] - b[0]) > 4 and (b[3] - b[1]) > 4:
            return 'ellipsoid'
    points = node.get('points') or []
    if len(points) < 3:
        return 'plane'
    p = np.asarray(points, dtype=np.float64)
    bw = float(p[:, 0].max() - p[:, 0].min())
    bh = float(p[:, 1].max() - p[:, 1].min())
    if bw < 4.0 or bh < 4.0:
        return 'plane'
    area = _polygon_area(p)
    fill = area / max(bw * bh, 1e-6)
    aspect = bw / max(bh, 1e-6)
    if fill < 0.90 and aspect > 1.8 and bw * bh > 120000:
        return 'folds'
    if fill > 0.60 and aspect < 3.2:
        return 'ellipsoid'
    if aspect < 0.85:
        return 'cylinder'
    return 'plane'


def surface_frame(size, node):
    """A normalized shallow surface: normals and brush flow, independent of subject."""
    w, h = size
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    x = 2 * x / max(1, w - 1) - 1
    y = 2 * y / max(1, h - 1) - 1
    model = node.get('form', {})
    kind = model.get('kind', 'auto')
    if kind == 'auto':
        kind = infer_form(node)

    if kind == 'ellipsoid':
        nx = x * 0.82
        ny = y * 0.68
        nz = np.sqrt(np.maximum(0.06, 1 - nx * nx - ny * ny))
        angle = 1.25 + x * 0.55 - y * 0.15
    elif kind == 'cylinder':
        nx = x * 0.85
        ny = np.full_like(x, -0.06)
        nz = np.sqrt(np.maximum(0.06, 1 - nx * nx))
        angle = 1.4 + x * 0.25
    elif kind == 'folds':
        gx = np.zeros_like(x)
        gy = np.zeros_like(y)
        ridges = model.get('ridges')
        if not ridges:
            ridges = [
                {'angle': 0.72, 'offset': -0.26, 'width': 0.32, 'height': 0.15},
                {'angle': 1.38, 'offset': 0.30, 'width': 0.27, 'height': 0.11},
                {'angle': 0.18, 'offset': 0.52, 'width': 0.42, 'height': 0.08},
            ]
        for fold in ridges:
            a = fold['angle']
            dx = np.cos(a)
            dy = np.sin(a)
            t = x * dx + y * dy - fold['offset']
            width = fold['width']
            height = fold['height']
            deriv = -2 * height * t / width ** 2 * np.exp(-(t / width) ** 2)
            gx += deriv * dx
            gy += deriv * dy
        nx = -gx
        ny = -gy
        nz = np.ones_like(x)
        angle = np.arctan2(gy, gx) + np.pi / 2
    else:
        normal = model.get('normal', [0, 0, 1])
        nx = np.full_like(x, normal[0])
        ny = np.full_like(x, normal[1])
        nz = np.full_like(x, normal[2])
        angle = np.full_like(x, model.get('flow', -0.65))

    length = np.sqrt(nx * nx + ny * ny + nz * nz)
    return (nx / length, ny / length, nz / length, angle)
