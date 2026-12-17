"""Style-owned pigment support for the final composition of each text layer.

The font provides geometry only. Native brush deposition remains responsible
for style; this support keeps fine text readable without a flat digital core.
"""
import numpy as np
from PIL import Image, ImageFilter


def pigment_support(mask, colour, under, settings, seed, identity, strength):
    width,height=mask.size
    # Stable across workers and animation frames, without Python's process hash.
    sequence=np.random.SeedSequence([int(seed),*identity.encode('utf-8')])
    rng=np.random.default_rng(sequence)
    def noise(columns,rows):
        grid=rng.integers(0,256,(max(2,rows),max(2,columns)),dtype=np.uint8)
        return np.asarray(Image.fromarray(grid).resize(mask.size,Image.Resampling.BILINEAR),float)/255-.5
    grain=noise(width,height)
    strokes=noise(round(width/settings['stroke_length']),round(height/2))
    base=np.asarray(under,float)
    grey=base.mean(axis=2)
    smooth=np.asarray(Image.fromarray(np.uint8(grey)).filter(ImageFilter.GaussianBlur(2)),float)
    relief=np.clip(grey-smooth,-12,12)*settings['substrate_strength']
    change=(grain*settings['grain']+strokes*settings['mottle']+relief)*strength
    pigment=np.clip(np.asarray(colour,float)[None,None,:]+change[...,None],0,255)
    # Subpixel softened contact; no open holes or geometric distortion of counters.
    edge=mask.filter(ImageFilter.GaussianBlur(settings['edge_softness']*strength))
    coverage=1-strength*(1-settings['coverage'])*np.clip(grain+.5,0,1)
    alpha=np.asarray(edge,float)/255*coverage
    return Image.fromarray(np.uint8(pigment)), Image.fromarray(np.uint8(alpha*255))
