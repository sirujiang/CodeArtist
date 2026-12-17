"""Starting brush for a new gallery style. Customize this per medium."""
import numpy as np
from .expressive import flat

def paint(p):
    if flat.get():
        return p.rgb.copy()
    angle = np.where(p.water, 0.0, p.direction) + 0.15 * p.noise(18, 12)
    body = p.strokes(p.rgb, angle, 18, 4, 1.1, 0.16, 17)
    edge = np.exp(-p.dist / 1.7)
    keep = np.where(p.graphics, 1.0, 0.75 * edge)[..., None]
    return body * (1 - keep) + p.rgb * keep + 2.5 * p.paper[..., None]
