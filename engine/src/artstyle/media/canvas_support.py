"""Procedural woven canvas support, shared across all deposited paint layers.
The weave pitch is an artistic calibration parameter, not identified fiber data.
"""
import numpy as np
class CanvasSupport:
    def __init__(self,size):
        y,x=np.mgrid[:size[1],:size[0]].astype(np.float32)
        pitch=max(1.1,size[0]/680*1.65)
        u=x/pitch+.08*np.sin(y/(pitch*17))
        v=y/pitch+.07*np.sin(x/(pitch*23))
        over=(np.floor(u).astype(int)+np.floor(v).astype(int))%2
        warp=.5+.5*np.cos(u*np.pi*2)
        weft=.5+.5*np.cos(v*np.pi*2)
        grain=np.mod(np.sin(x*12.9898+y*78.233)*43758.5453,1)
        self.tooth=np.clip(.18+.68*np.where(over,warp,weft)+.14*grain,0,1).astype(np.float32)
    def contact(self,box,load):
        x0,y0,x1,y1=box
        # Valleys receive less paint until earlier layers fill the fabric tooth.
        bare=.82+.18*self.tooth[y0:y1,x0:x1]
        fill=np.clip(load/1.5,0,1)
        return bare+(1-bare)*fill
