"""Persistent height field with replayable pigment deposition and relighting."""
import math
import numpy as np
from PIL import Image,ImageDraw
from .substrate import canvas_relief
from .layers import deposit,MODES

class OilFilm:
 def __init__(self,size,seed):
  self.size=size;self.substrate=canvas_relief(size,seed)
  self.height=np.zeros_like(self.substrate);self.operations=0;self.strokes=0

 def paint(self,image,points,color,rng,mode,load=1,opacity=1,angle=0):
  if mode not in MODES:raise ValueError('Unknown oil layer mode')
  if not math.isfinite(load) or not 0<=load<=4:raise ValueError('paint_load must be finite in [0,4]')
  if opacity==0 or load==0:return
  w,h=self.size;mask=Image.new('L',self.size)
  ImageDraw.Draw(mask).polygon([(x*w,y*h) for x,y in points],fill=255)
  box=mask.getbbox()
  if not box:return
  x0,y0,x1,y1=box;clip=np.asarray(mask.crop(box),float)/255
  arr=np.asarray(image.crop(box),float).copy();hh,ww=clip.shape
  height=self.height[y0:y1,x0:x1];support=self.substrate[y0:y1,x0:x1]
  scale=max(.25,min(w,h)/720)
  length,width=38*scale,11*scale
  count=max(1,round(float(clip.sum())/max(1,length*width)*2.5))
  if mode in ('underpaint','glaze'):
   arr,dh=deposit(arr,color,clip*opacity,height+support,mode,load)
   height+=dh
  else:
   for _ in range(count):
    cx=rng.uniform(0,ww);cy=rng.uniform(0,hh);theta=angle+rng.uniform(-.3,.3)
    le=length*rng.uniform(.6,1.5);wi=width*rng.uniform(.6,1.4)
    radius=math.hypot(le,wi)*.6
    a=max(0,int(cx-radius));b=max(0,int(cy-radius));c=min(ww,math.ceil(cx+radius));d=min(hh,math.ceil(cy+radius))
    yy,xx=np.mgrid[b:d,a:c];dx=xx-cx;dy=yy-cy
    u=(dx*np.cos(theta)+dy*np.sin(theta))/(le*.5)
    v=(-dx*np.sin(theta)+dy*np.cos(theta))/(wi*.5)
    body=np.clip((1-abs(u)**6)*3,0,1)*np.clip((1-abs(v)**4)*3,0,1)
    ridges=.78+.22*np.cos(v*17+rng.uniform(-1,1))
    coverage=body*ridges*clip[b:d,a:c]*opacity
    rgb,dh=deposit(arr[b:d,a:c],color,coverage,height[b:d,a:c]+support[b:d,a:c],mode,load)
    arr[b:d,a:c]=rgb;height[b:d,a:c]+=dh;self.strokes+=1
  image.paste(Image.fromarray(np.clip(arr,0,255).astype('uint8')),(x0,y0))
  self.operations+=1

 def render(self,image,light=(-.5,-.6,.8)):
  scale=max(.25,min(self.size)/720)
  gy,gx=np.gradient(self.substrate+self.height)
  nx=-gx*3/scale;ny=-gy*3/scale;nz=np.ones_like(nx)
  norm=np.sqrt(nx*nx+ny*ny+nz*nz)
  light=np.asarray(light,float);light=light/np.linalg.norm(light)
  diffuse=np.maximum(0,(nx*light[0]+ny*light[1]+nz*light[2])/norm)
  # Normalize flat paint to preserve its value; light is never baked into pigment.
  shade=.65+.35*diffuse/max(.1,light[2])
  return Image.fromarray(np.clip(np.asarray(image,float)*shade[...,None],0,255).astype('uint8'))
