"""Engine pigments implementation; profile data is supplied explicitly."""
"""Semantic pigment families, material ramps and nonperiodic multiscale pigment variation."""
import numpy as np
from PIL import Image

def resolve_color(role, style):
    if role not in style['palette']:
        raise ValueError('Unknown role: ' + role)
    return np.array(style['palette'][role], dtype=float)

def shade_field(size, role, style, seed, node=None):
    n = node or {}
    w, h = size
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[:h, :w]
    x = x / max(1, w - 1)
    y = y / max(1, h - 1)
    roles = n.get('ramp', style.get('ramps', {}).get(role, [role, role]))
    cols = np.array([resolve_color(k, style) for k in roles])
    mode = n.get('surface', 'wash')
    axis = n.get('axis', 'y')
    t = x if axis == 'x' else y
    if mode == 'round':
        t = (1 - np.cos(x * np.pi * 2)) * 0.5
    if mode == 'radial':
        t = np.clip(np.sqrt(((x - 0.42) * 1.4) ** 2 + ((y - 0.35) * 1.2) ** 2), 0, 1)
    if mode == 'fold':
        t = np.clip(0.5 + 0.43 * np.sin(4.3 * x + 2.4 * y + n.get('phase', 0)) + 0.08 * np.sin(y * 8), 0, 1)
    idx = t * (len(cols) - 1)
    lo = np.floor(idx).astype(int)
    hi = np.minimum(lo + 1, len(cols) - 1)
    a = (idx - lo)[..., None]
    rgb = cols[lo] * (1 - a) + cols[hi] * a
    for step, amp in [(83, style['mottle'] * (0.12 if role == 'paper' else 1)), (17, style['mottle'] * (0.12 if role == 'paper' else 1) * 0.32)]:
        grid = rng.integers(0, 256, (max(2, h // step), max(2, w // step)), dtype=np.uint8)
        noise = np.asarray(Image.fromarray(grid).resize((w, h), Image.Resampling.BICUBIC), dtype=float) / 255 - 0.5
        rgb += noise[..., None] * amp
    family = style.get('pigment_families', {}).get(role)
    if family:
        grid = rng.integers(0, 256, (max(2, h // 64), max(2, w // 64)), dtype=np.uint8)
        blend = np.asarray(Image.fromarray(grid).resize((w, h), Image.Resampling.BICUBIC), dtype=float) / 255
        target = resolve_color(family, style)
        amount = blend[..., None] * style.get('pigment_mix', 0.12)
        rgb = rgb * (1 - amount) + target * amount
    rgb += rng.normal(0, style['grain'], (h, w, 1))
    return np.clip(rgb, 0, 255).astype('uint8')
