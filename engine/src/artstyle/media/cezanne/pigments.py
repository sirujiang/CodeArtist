"""Form- and reference-driven chromatic modulation for the Cezanne medium.

The field is a *palette* of adjacent colour notes, not a smooth Lambert ramp:
value, warm/cool temperature and low-frequency pigment mottling all vary
independently, so a plane region still carries the uneven colour of loaded oil.
"""
import numpy as np
from PIL import Image

from .geometry import surface_frame


def resolve_color(role, style):
    return np.array(style['palette'][role], dtype=np.float32)


def _noise(size, rng, cell):
    """Smooth low-frequency value noise used as a pigment-mottle field."""
    w, h = size
    cell = max(1.0, float(cell))
    gw = max(2, int(w / cell) + 2)
    gh = max(2, int(h / cell) + 2)
    grid = rng.random((gh, gw)).astype(np.float32)
    im = Image.fromarray((grid * 255).astype(np.uint8))
    im = im.resize((w, h), Image.Resampling.BICUBIC)
    return np.asarray(im, dtype=np.float32) / 255.0


def _smooth(t):
    return t * t * (3.0 - 2.0 * t)


def _reference_tint(style, role):
    """A nearby colour from the archived reference histogram, if available."""
    model = style.get('_color_model')
    if not model:
        return None
    try:
        rgb = np.asarray(model['rgb'], dtype=np.float32)
        base = resolve_color(role, style)
        i = int(np.argmin(np.sum((rgb - base) ** 2, axis=1)))
        neigh = model.get('neighbors', [{}])[i].get('indices', [i])
        j = neigh[1] if len(neigh) > 1 else neigh[0]
        return rgb[j]
    except Exception:
        return None


def shade_field(size, role, style, seed, node=None):
    """Build a patchy, warm-lit / cool-shadowed colour field for one region."""
    n = node or {}
    w, h = size
    nx, ny, nz, flow = surface_frame(size, n)

    light = np.array(style['light_direction'], dtype=np.float32)
    light /= np.linalg.norm(light)
    lam = np.clip(nx * light[0] + ny * light[1] + nz * light[2], 0.0, 1.0)

    # A canvas-wide light direction keeps adjacent objects coherent.  It is
    # deliberately soft: local form still owns most of the value structure.
    origin = n.get('_origin')
    canvas = n.get('_canvas')
    if origin is not None and canvas is not None:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        gx = (origin[0] + xx) / max(1.0, float(canvas[0]))
        gy = (origin[1] + yy) / max(1.0, float(canvas[1]))
        gl = np.clip(0.92 - 0.62 * gx - 0.34 * gy, 0.0, 1.0)
        lam = np.clip(0.62 * lam + 0.38 * gl, 0.0, 1.0)
    else:
        lam = np.clip(0.82 * lam + 0.09, 0.0, 1.0)

    rng = np.random.default_rng(int(seed) & 0xFFFFFFFF)
    scale = max(3.0, min(w, h) / 5.5)
    n1 = _noise(size, rng, scale)
    n2 = _noise(size, rng, max(2.0, scale / 4.0))

    # Value, mottle and a second fine octave decide where we sit in the family.
    q = np.clip(0.04 + 0.84 * lam + 0.14 * (n1 - 0.5) + 0.04 * (n2 - 0.5), 0.0, 1.0)

    tones = n.get('tones') or style.get('tone_families', {}).get(role) or [role, role, role]
    colors = np.array([resolve_color(k, style) for k in tones], dtype=np.float32)
    if len(colors) == 1:
        colors = np.repeat(colors, 3, axis=0)

    f = q * (len(colors) - 1)
    lo = np.floor(f).astype(int)
    hi = np.minimum(lo + 1, len(colors) - 1)
    t = _smooth(f - lo)[..., None]
    field = colors[lo] * (1.0 - t) + colors[hi] * t

    # Warm light / cool shadow.  This is a chromatic move, not just a value move.
    temp = np.clip((lam - 0.5) * 1.15 + 0.38 * (n1 - 0.5), -1.0, 1.0)
    field[..., 0] += temp * 8.0
    field[..., 1] += temp * 1.5
    field[..., 2] -= temp * 7.0

    # Uneven oil: a little green-red mottling independent of the light ramp.
    chrom = np.clip(n2 - 0.5, -1.0, 1.0)
    field[..., 0] += chrom * 2.5
    field[..., 1] -= chrom * 0.5
    field[..., 2] += chrom * 2.0

    # Let the archived reference palette tint a small, spatially varying fraction.
    anchored = role in style.get("reference_anchored_roles", [])
    tint = None if anchored else _reference_tint(style, role)
    if tint is not None:
        s = np.clip(0.07 * n1 + 0.02, 0.0, 1.0)[..., None]
        field = field * (1.0 - s) + tint * s

    # Settle the surface and open the value range: deep shadows, warm lights.
    if not anchored:
        field = (field - 118.0) * 1.08 + 96.0
        gray = field.mean(axis=2, keepdims=True)
        field = field * 0.82 + gray * 0.18

    return np.clip(field, 0, 255).astype('uint8')
