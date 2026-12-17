"""Engine pigments implementation; profile data is supplied explicitly."""
import numpy as np
from PIL import ImageColor

def resolve_color(role, style):
    return np.array(ImageColor.getrgb(style['palette'].get(role, role)), dtype=float)

def mix_stops(position, stops, style):
    out = np.zeros((*position.shape, 3), dtype=float)
    for c in range(3):
        out[:, :, c] = np.interp(position, [p for p, r in stops], [resolve_color(r, style)[c] for p, r in stops])
    return out
