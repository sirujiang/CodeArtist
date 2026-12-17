"""Independent loaded-bristle relief and regional motif primitives."""
from PIL import Image,ImageDraw,ImageColor
import math,numpy as np

def stroke(im,x,y,length,width,c,angle,r,opacity=190):
 d=ImageDraw.Draw(im,'RGBA');rgb=ImageColor.getrgb(c);u,v=math.cos(angle),math.sin(angle)
 pts=[]
 for theta in [j*math.tau/14 for j in range(14)]:
  a=math.cos(theta)*.5*r.uniform(.9,1.1);b=math.sin(theta)*.5*r.uniform(.9,1.1)
  pts.append((x+u*length*a-v*width*b+r.uniform(-1,1),y+v*length*a+u*width*b))
 d.polygon(pts,fill=rgb+(opacity,))
 for j in range(max(2,int(width/2))):
  off=r.uniform(-.4,.4)*width;delta=r.randint(-14,20);cc=tuple(max(0,min(255,t+delta)) for t in rgb)
  d.line([(x-u*length*.44-v*off,y-v*length*.44+u*off),(x+u*length*.44-v*off,y+v*length*.44+u*off)],fill=cc+(int(opacity*.45),),width=1)

def loaded_brush(d,hd,x,y,length,width,angle,rgb,r,height,fast=False):
 # A curved flat-bristle stroke carries several close pigment tones in one pass.
 ux,uy=math.cos(angle),math.sin(angle);vx,vy=-uy,ux
 bow=r.uniform(-.14,.14)*length
 bristles=max(4,int(width*(1.15 if fast else 1.8)))
 samples=6 if fast else 9
 for j in range(bristles):
  q=(j/max(1,bristles-1)-.5)*width
  start=r.uniform(-.51,-.36);end=r.uniform(.36,.52)
  points=[]
  for k in range(samples):
   t=start+(end-start)*k/max(1,samples-1);curve=math.sin((t+.5)*math.pi)*bow
   points.append((x+ux*t*length+vx*(q+curve),y+uy*t*length+vy*(q+curve)))
  delta=r.uniform(-8,9);cc=tuple(max(0,min(255,int(v+delta))) for v in rgb)
  d.line(points,fill=cc,width=2)
  ridge=int(height+r.uniform(-12,12));hd.line(points,fill=max(0,min(255,ridge)),width=r.choice([1,1,2]))

def paint_shape(im,n,s,r):
 from PIL import ImageFilter
 w,h=im.size;mask=Image.new('L',im.size);ImageDraw.Draw(mask).polygon([(x*w,y*h) for x,y in n['points']],fill=255)
 bounds=mask.getbbox()
 if not bounds:return
 x0,y0,x1,y1=bounds;ww=x1-x0;hh=y1-y0;pal=np.array([ImageColor.getrgb(c) for c in s['palette'][n['palette']]],float)
 base=pal.mean(axis=0);layer=Image.new('RGB',(ww,hh),tuple(base.astype(int)));heightmap=Image.new('L',(ww,hh),60)
 d=ImageDraw.Draw(layer);hd=ImageDraw.Draw(heightmap)
 role=n['palette'];fur=role in ['fur','furshade'];size=18 if fur else 35
 if ww<15 or hh<12:size=7
 routed=n.get('semantic_routed',False)
 if routed:size=max(3,min(size*.65,n.get('length',10)*w/1000))
 fast=bool(s.get('_fast_video',False))
 count=max(5,int(ww*hh/(size*size*(.34 if fast else .20))))
 for j in range(count):
  x=r.uniform(0,ww);y=r.uniform(0,hh)
  le=r.uniform(size*.65,size*1.65);wi=r.uniform(size*.23,size*.60)
  if routed:wi=min(wi,max(1,n.get('width',4)*w/1000))
  angle=n.get('angle',1.5)+r.uniform(-.3,.3)
  if fur:angle=1.5+(x/max(1,ww)-.5)*.9+r.uniform(-.3,.3)
  chosen=pal[r.randrange(len(pal))];rgb=base*.58+chosen*.42+r.uniform(-4,4)
  loaded_brush(d,hd,x,y,le,wi,angle,rgb,r,r.uniform(75,145),fast)
 # Relief is lit once across all materials, making overlapping strokes tangible.
 hm=np.asarray(heightmap.filter(ImageFilter.GaussianBlur(.65)),float)
 gy,gx=np.gradient(hm) if min(ww,hh)>1 else (np.zeros((hh,ww)),np.zeros((hh,ww)))
 relief=np.clip((-gx*.55-gy*.75)*.48,-14,16)
 arr=np.asarray(layer,float)+relief[:,:,None]
 if fur:arr+=(.5-np.mgrid[:hh,:ww][1]/max(1,ww))[:,:,None]*8
 layer=Image.fromarray(arr.clip(0,255).astype('uint8'))
 # Several crossing bristle passes break the contour before the interior is laid down.
 edge_layer=Image.new('RGB',im.size);edge_layer.paste(im)
 ed=ImageDraw.Draw(edge_layer);eh=Image.new('L',im.size);ehd=ImageDraw.Draw(eh)
 pts=[(x*w,y*h) for x,y in n['points']]
 scale=s.get('edge_brush',{}).get('scale',1)
 if min(ww,hh)>14 and not routed:
  for phase in range(2 if fast else 3):
   for k,a in enumerate(pts):
    b=pts[(k+1)%len(pts)];dx=b[0]-a[0];dy=b[1]-a[1];dist=math.hypot(dx,dy)
    steps=max(1,int(dist/(7 if fast else 5)));tangent=math.atan2(dy,dx)
    for j in range(steps):
     if r.random()<.22:continue
     t=(j+r.random())/steps;x=a[0]+dx*t;y=a[1]+dy*t
     angle=tangent+r.uniform(-.9,.9)+(phase-1)*.35
     le=r.uniform(4,12)*scale;wi=r.uniform(2,5)*scale
     col=base*.65+pal[r.randrange(len(pal))]*.35+r.uniform(-5,5)
     loaded_brush(ed,ehd,x+r.uniform(-1.7,1.7),y+r.uniform(-1.7,1.7),le,wi,angle,col,r,r.uniform(70,120),fast)
  im.paste(edge_layer)
 # Broken outer pigment remains visible beyond the softer inner stroke mass.
 im.paste(layer,(x0,y0),mask.crop(bounds).filter(ImageFilter.GaussianBlur(.2 if routed else .8)))


def paint_pattern(im,n,s,r):
 # Motif brushes accept placement regions independently of product geometry.
 if n['pattern']=='rose_wallpaper':
  x0,y0,x1,y1=n['region']
  for row in range(6):
   for col in range(8):
    x=x0+col*(x1-x0)/7+(row%2)*.055;y=y0+row*(y1-y0)/5
    if any(a<x<b and c<y<d for a,c,b,d in n.get('exclude',[])):continue
    for j in range(4):
     xx=x+r.uniform(-.022,.022);yy=y+r.uniform(-.02,.02)
     stroke(im,xx*im.width,yy*im.height,r.uniform(10,20),r.uniform(6,12),r.choice(s['palette']['rose']),r.uniform(-2,2),r,220)
     stroke(im,(xx+.009)*im.width,(yy+.012)*im.height,r.uniform(7,14),5,r.choice(s['palette']['leaf']),r.uniform(-2,2),r,225)
 else:
  x0,y0,x1,y1=n['region'];cols=n.get('cols',5);rows=n.get('rows',2)
  for row in range(rows):
   for col in range(cols):
    cx=(x0+(col+.5)*(x1-x0)/cols)*im.width;cy=(y0+(row+.5)*(y1-y0)/rows)*im.height
    rx=(x1-x0)/cols*im.width*.40;ry=(y1-y0)/rows*im.height*.40
    rot=r.uniform(-.8,.8);direction=r.choice([-1,1]);points=[]
    for j in range(80):
     t=j/79;theta=direction*(t*math.pi*2.25)+rot;rad=.16+.84*t
     points.append((cx+math.cos(theta)*rx*rad,cy+math.sin(theta)*ry*rad))
    for j in range(1,len(points)):
     if r.random()<.10:continue
     x,y=points[j];px,py=points[j-1];angle=math.atan2(y-py,x-px)
     stroke(im,x,y,4.5,r.uniform(2.3,4.8),r.choice(s['palette']['quilt_scroll']),angle,r,r.randint(170,235))
