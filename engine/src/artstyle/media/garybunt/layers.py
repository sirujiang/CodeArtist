"""Layer deposition laws. RGB optical approximation, not spectral pigment data."""
import numpy as np
MODES=('underpaint','glaze','scumble','impasto')

def deposit(old_rgb, color, coverage, topography, mode, load):
 a=np.clip(coverage,0,1)
 if mode=='underpaint':
  alpha=a*(1-np.exp(-3*load));dh=a*.018*load
 elif mode=='glaze':
  alpha=a*(1-np.exp(-.24*load));dh=a*.006*load
 elif mode=='scumble':
  # Dry brush touches existing ridges; valleys retain the previous pigment.
  mean=topography.mean();spread=max(.008,float(topography.std()))
  contact=np.clip(.35+(topography-mean)/(2*spread),0,1)
  a=a*contact;alpha=a*(1-np.exp(-2.4*load));dh=a*.045*load
 elif mode=='impasto':
  alpha=a*(1-np.exp(-4*load));dh=a*.22*load
 else:raise ValueError('Unknown oil layer mode: '+str(mode))
 color=np.asarray(color,dtype=float)
 if mode=='glaze':
  # Transmissive tint keeps underpainting information; no opaque repaint.
  target=old_rgb*(.35+.65*color/255)
 else:target=color
 return old_rgb*(1-alpha[...,None])+target*alpha[...,None],dh
