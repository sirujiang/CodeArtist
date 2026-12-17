"""Small-area acrylic deposition: loaded stroke, dry edge, shared canvas tooth."""
import math
import numpy as np
from PIL import Image
from ..acrylic_process import film_for

def deposit(image,x,y,length,width,angle,color,rng,alpha=255,*,footprint='standard'):
    if length<=0 or width<=0 or alpha<=0:return
    c,s=math.cos(angle),math.sin(angle)
    pad=2+max(length,width)*.7
    x0=max(0,int(x-pad));y0=max(0,int(y-pad))
    x1=min(image.width,math.ceil(x+pad));y1=min(image.height,math.ceil(y+pad))
    if x1<=x0 or y1<=y0:return
    yy,xx=np.mgrid[y0:y1,x0:x1].astype(float)
    u=((xx-x)*c+(yy-y)*s)/max(.6,length*.5)
    v=(-(xx-x)*s+(yy-y)*c)/max(.6,width*.5)
    phase=rng.uniform(0,math.tau);load=rng.uniform(.90,1.0)
    # Rounded contact, slightly displaced by brush pressure. No square shoulders.
    radius=np.sqrt((u+.06*v*v)**2+(v+.045*np.sin(u*3+phase))**2)
    theta=np.arctan2(v,u)
    edge=1+.07*np.sin(theta*3+phase)+.035*np.sin(theta*5-phase)
    coverage=np.clip((edge-radius)*max(2,min(length,width)*.20),0,1)
    scale=image.width/680
    # Canvas is sampled in shared coordinates, not randomized per dab.
    weave=.5+.25*np.sin(xx/max(.4,scale)*math.pi)*np.sin(yy/max(.4,scale)*math.pi)+.16*np.sin(xx/max(.4,scale)*2.3+yy/max(.4,scale)*1.7)
    dry=np.clip((radius-.55)*1.7,0,1)
    tooth=np.clip(1-dry*(.12+.22*weave),0,1)
    # Low-amplitude pigment granulation, without shiny grooves.
    bristle=np.mod(np.sin(xx*12.9898+yy*78.233)*43758.5453,1)
    film=film_for(image)
    history=film.load[y0:y1,x0:x1]
    # Loaded belly deposits opaque paint; the lifting tip runs out along bristle
    # channels. Gaps expose the actual earlier layer rather than dark noise.
    channels=.5+.5*np.sin(v*max(6,width*.8)+phase+.7*np.sin(u*3))
    depletion=np.clip((u+.2)/1.2,0,1)
    dry_strength=.30 if footprint=='dry' else .13
    skips=np.clip((channels-.55)*2.2,0,1)*depletion
    skips*=dry_strength*(.8+.2*np.clip(history,0,1))
    opacity=coverage*tooth*load*(alpha/255)*(1-.035*bristle)*(1-skips)
    # Pigment load varies along the gesture; no synthetic white specular ridge.
    shade=1+.012*np.sin(u*3+phase)-.018*bristle
    rgb=np.clip(np.asarray(color)[None,None,:]*shade[:,:,None],0,255)
    under=np.asarray(image.crop((x0,y0,x1,y1))).astype(float)
    out=film.composite(under,rgb,opacity,(x0,y0,x1,y1))
    image.paste(Image.fromarray(np.uint8(np.clip(out,0,255))),(x0,y0))
