"""Reference-guided brush planning, separate from the oil deposition model.

Samples reference colours and tangent directions; never composites reference
pixels onto the result. This is reconstruction, not text-to-scene generation.
"""
import time
import numpy as np
from PIL import Image
from .film import OilFilm
from .layers import deposit


def repaint(reference, seed=41, progress=None):
 import cv2
 ref=np.asarray(reference.convert('RGB'),np.float32)
 h,w=ref.shape[:2];rng=np.random.default_rng(seed)
 film=OilFilm((w,h),seed)
 paint=np.empty_like(ref);paint[:]=[166,153,133]
 layers=[];started=time.perf_counter()
 # Broad ground, body colours, patterned marks, then selected small details.
 for name,step,length,width,threshold in [
  ('lean ground',20,74,42,0),('body paint',10,30,17,8),
  ('patterns and forms',5,13,7,10),('fine marks',3,6,3.3,15)]:
  target=cv2.GaussianBlur(ref,(0,0),max(.4,width*.09))
  gray=cv2.cvtColor(target,cv2.COLOR_RGB2GRAY)
  gx=cv2.Sobel(gray,cv2.CV_32F,1,0);gy=cv2.Sobel(gray,cv2.CV_32F,0,1)
  locations=[(x,y) for y in range(step//2,h,step) for x in range(step//2,w,step)]
  rng.shuffle(locations);counts={};n=0
  for x,y in locations:
   x=int(np.clip(x+rng.integers(-max(1,step//3),max(2,step//3+1)),0,w-1))
   y=int(np.clip(y+rng.integers(-max(1,step//3),max(2,step//3+1)),0,h-1))
   color=target[y,x]
   err=float(np.mean(np.abs(paint[y,x]-color)))
   if err<threshold:continue
   gradient=float(np.hypot(gx[y,x],gy[y,x]))
   theta=float(np.arctan2(gy[y,x],gx[y,x])+np.pi/2) if gradient>20 else float(rng.normal(1.35,.45))
   le=length*rng.uniform(.65,1.25);wi=width*rng.uniform(.7,1.15)
   radius=np.hypot(le,wi)*.55
   x0=max(0,int(x-radius));x1=min(w,int(x+radius)+1)
   y0=max(0,int(y-radius));y1=min(h,int(y+radius)+1)
   yy,xx=np.mgrid[y0:y1,x0:x1];dx=xx-x;dy=yy-y
   u=(dx*np.cos(theta)+dy*np.sin(theta))/(le*.5)
   v=(-dx*np.sin(theta)+dy*np.cos(theta))/(wi*.5)
   body=np.clip((1-abs(u)**6)*3,0,1)*np.clip((1-abs(v)**4)*3,0,1)
   if name!='lean ground':
    # Limit strokes at colour boundaries, retaining small faces and motifs.
    difference=np.mean(np.abs(target[y0:y1,x0:x1]-color),axis=2)
    body*=np.clip(1-(difference-12)/38,0,1)
   body*=.88+.12*np.cos(v*19+rng.uniform(-2,2))
   value=float(color.mean())
   if name=='lean ground':mode='underpaint';load=1.3
   elif value>175 and rng.random()<.55:mode='impasto';load=.42
   elif name=='patterns and forms' and rng.random()<.18:mode='scumble';load=.9
   elif err<24 and np.all(color<paint[y,x]) and rng.random()<.15:mode='glaze';load=.6
   else:mode='underpaint';load=1.1
   region=paint[y0:y1,x0:x1];height=film.height[y0:y1,x0:x1]
   rgb,dh=deposit(region,color,body,height+film.substrate[y0:y1,x0:x1],mode,load)
   paint[y0:y1,x0:x1]=rgb;height+=dh
   counts[mode]=counts.get(mode,0)+1;n+=1
  film.strokes+=n;film.operations+=1
  layers.append({'name':name,'strokes':n,'modes':counts,'elapsed_seconds':round(time.perf_counter()-started,2)})
  if progress:progress(layers[-1])
 albedo=Image.fromarray(np.clip(paint,0,255).astype('uint8'))
 return albedo,film,{'layers':layers,'total_strokes':film.strokes,'seconds':round(time.perf_counter()-started,2),'reference_guided':True,'note':'Reference photo already contains illumination. Relighting is diagnostic, not recovery of original physical surface.'}
