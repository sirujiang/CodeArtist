"""Primed canvas relief, independent of objects and scene geometry."""
import numpy as np

def canvas_relief(size, seed):
 w,h=size;yy,xx=np.mgrid[:h,:w];scale=max(.25,min(size)/720)
 rng=np.random.default_rng(seed)
 # Dimensionless heights; not measured millimetres or a claimed fibre species.
 warp=np.sin(xx*2*np.pi/(3.1*scale)+.13*np.sin(yy*.08))
 weft=np.sin(yy*2*np.pi/(3.6*scale)+.13*np.sin(xx*.07))
 return ((warp+weft)*.012+rng.normal(0,.002,(h,w))).astype(np.float32)
