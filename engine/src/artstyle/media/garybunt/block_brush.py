"""Loaded block brush: pigment variation belongs to individual marks, not a filter."""
import math,random
import numpy as np
from PIL import Image,ImageDraw,ImageColor
from ...core.contracts import seed_for
from ...core.geometry import footprint, ellipse_points

class BlockBrushSurface:
 def __init__(self,profile,size,seed,families):
  self.size=size;self.seed=seed;self.families=families
  self.rgb=np.full((size[1],size[0],3),210.,np.float32)
  self.height=np.zeros((size[1],size[0]),np.float32);self.strokes=0
 def apply(self,op):
  rng=random.Random(seed_for(self.seed,op['id']));w,h=self.size
  pts=ellipse_points(op['box']) if op['kind']=='ellipse' else op['points']
  if op['kind']=='stroke':pts=footprint(pts,self.size,op.get('width',2)*w/1000,[1,1])
  mask=Image.new('L',self.size);ImageDraw.Draw(mask).polygon([(x*w,y*h) for x,y in pts],fill=255)
  box=mask.getbbox()
  if not box:return
  x0,y0,x1,y1=box;clip=np.asarray(mask.crop(box),float)/255;hh,ww=clip.shape
  pal=np.asarray(self.families[op['pigment']],float);base=np.median(pal,axis=0)
  arr=self.rgb[y0:y1,x0:x1];height=self.height[y0:y1,x0:x1]
  # Opaque lean body preserves object occlusion; no substrate pattern is imposed.
  alpha=clip[...,None]*.97;arr[:]=arr*(1-alpha)+base*alpha
  height[:]=height*(1-clip*.9)+clip*.008
  angle=op.get('options',{}).get('angle',0)
  for scale in (1.7,1.0):
   length=min(23*scale,max(3,ww*.65));width=min(10*scale,max(2,hh*.4))
   count=max(3,int(clip.sum()/max(2,length*width)*2.2))
   for _ in range(count):
    x=rng.uniform(0,ww);y=rng.uniform(0,hh);theta=angle+rng.uniform(-.65,.65)
    le=length*rng.uniform(.5,1.3);wi=width*rng.uniform(.5,1.3)
    radius=math.hypot(le,wi)*.65
    a=max(0,int(x-radius));b=max(0,int(y-radius));c=min(ww,math.ceil(x+radius));d=min(hh,math.ceil(y+radius))
    if c<=a or d<=b:continue
    yy,xx=np.mgrid[b:d,a:c];u=((xx-x)*math.cos(theta)+(yy-y)*math.sin(theta))/(le*.5)
    v=(-(xx-x)*math.sin(theta)+(yy-y)*math.cos(theta))/(wi*.5)
    # Uneven brush ends, a broad body, and pressure thinning at its edges.
    tip=1-abs(u+np.sin(v*4)*.07)**8
    body=np.clip(tip*5,0,1)*np.clip((1-abs(v)**6)*4,0,1)
    contact=body*clip[b:d,a:c]
    color=pal[rng.randrange(len(pal))]*.38+base*.62
    alpha=contact*rng.uniform(.45,.85)
    target=arr[b:d,a:c];target[:]=target*(1-alpha[...,None])+color*alpha[...,None]
    height[b:d,a:c]+=contact*.012;self.strokes+=1
 def snapshot(self):
  # No global grain, weave, relief filter or source-image pixels.
  return Image.fromarray(np.clip(self.rgb,0,255).astype('uint8'))
