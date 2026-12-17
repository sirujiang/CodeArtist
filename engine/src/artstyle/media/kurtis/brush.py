from PIL import Image,ImageDraw,ImageFilter,ImageColor
import numpy as np,math

def broken_wave(im,x,y,length,width,c,r,alpha=210):
 d=ImageDraw.Draw(im,'RGBA');rgb=ImageColor.getrgb(c) if isinstance(c,str) else c
 points=[]
 for j in range(13):
  t=j/12;points.append((x+(t-.5)*length,y+math.sin(t*5+r.uniform(-.4,.4))*width*.5))
 if width>3:
  lower=[(xx,yy+width*r.uniform(.35,.9)) for xx,yy in points[::-1]]
  d.polygon(points+lower,fill=tuple(rgb)+(int(alpha*.85),))
 for j in range(12):
  if r.random()<.14:continue
  d.line(points[j:j+2],fill=tuple(rgb)+(alpha,),width=max(1,int(width*r.uniform(.3,1))))
 for j in range(int(length*.22)):
  xx=x+r.uniform(-.5,.5)*length;yy=y+r.uniform(-1.4,1.4)*width
  d.point((xx,yy),fill=tuple(rgb)+(int(alpha*.65),))

def cloud_field(size,rng):
 w,h=size;out=np.zeros((h,w))
 for step,weight in [(6,.55),(17,.28),(48,.12),(140,.05)]:
  a=Image.fromarray(rng.integers(0,256,(max(3,int(step*h/w)),step),dtype=np.uint8)).resize(size,Image.Resampling.BICUBIC)
  out+=np.asarray(a,float)/255*weight
 return out


def oil_dab(im,x,y,length,width,c,angle,r):
 d=ImageDraw.Draw(im,'RGBA');rgb=ImageColor.getrgb(c);ux,uy=math.cos(angle),math.sin(angle);vx,vy=-uy,ux
 pts=[]
 for j in range(12):
  t=j*math.tau/12;a=math.cos(t)*length*.5*r.uniform(.88,1.1);b=math.sin(t)*width*.5*r.uniform(.8,1.15)
  pts.append((x+ux*a+vx*b,y+uy*a+vy*b))
 d.polygon(pts,fill=rgb+(r.randint(165,235),))
 for j in range(max(2,int(width))):
  off=r.uniform(-.4,.4)*width;v=r.randint(-12,18);col=tuple(max(0,min(255,z+v)) for z in rgb)
  d.line([(x-ux*length*.4+vx*off,y-uy*length*.4+vy*off),(x+ux*length*.4+vx*off,y+uy*length*.4+vy*off)],fill=col+(100,),width=1)

def painted_shape(im,n,r):
 w,h=im.size;mask=Image.new('L',im.size);ImageDraw.Draw(mask).polygon([(x*w,y*h) for x,y in n['points']],fill=255)
 box=mask.getbbox()
 if not box:return
 x0,y0,x1,y1=box;ww=x1-x0;hh=y1-y0
 # Continuous underpaint carries colour structure; fine dabs follow it.
 unit=w/1000;stroke_scale=n.get('stroke_scale',1)
 layer=im.copy()
 count=max(7,int(ww*hh/max(5,12*unit*unit)));pal=n['colors']
 field=None
 if 'palette_contrast' in n:
  pigments=np.asarray([ImageColor.getrgb(c) for c in pal],float)
  pigments=pigments[np.argsort(pigments @ np.array([.2126,.7152,.0722]))]
  yy,xx=np.mgrid[:hh,:ww]
  tone=.72*(1-yy/max(1,hh-1))+.28*(1-xx/max(1,ww-1))
  tone=np.clip(.5+(tone-.5)*n['palette_contrast'],0,1)
  position=tone*(len(pigments)-1)
  lo=position.astype(int);hi=np.minimum(lo+1,len(pigments)-1)
  mix=(position-lo)[...,None]
  field=pigments[lo]*(1-mix)+pigments[hi]*mix
  layer.paste(Image.fromarray(np.uint8(np.rint(field).clip(0,255))),(x0,y0))
 else:
  ImageDraw.Draw(layer).polygon([(x*w,y*h) for x,y in n['points']],fill=pal[0])
 for j in range(count):
  x=r.randrange(x0,x1);y=r.randrange(y0,y1)
  if mask.getpixel((x,y))<128:continue
  length=r.uniform(4,min(14,max(5,hh/unit*.35)))*unit*stroke_scale
  width=r.uniform(.8,min(3.2,max(1.2,ww/unit*.12)))*unit*stroke_scale
  angle=n.get('angle',1.45)+r.uniform(-.25,.25)
  if field is None:
   colour=r.choice(pal)
  else:
   # Nearby strokes share the local pigment, avoiding random light/dark chips.
   rgb=np.clip(field[y-y0,x-x0]+r.uniform(-3,3),0,255)
   colour='#%02x%02x%02x'%tuple(np.rint(rgb).astype(int))
  oil_dab(layer,x,y,max(.8,length),max(.5,width),colour,angle,r)
 im.paste(layer,(0,0),mask)


def moonlit_clouds(im,cfg,style):
 import random
 r=random.Random(791);rng=np.random.default_rng(791);w,h=im.size;sh=int(cfg['horizon']*h);Y,X=np.mgrid[:sh,:w];xn=X/w;yn=Y/h;mx,my=cfg['moon']
 # Stretched layered turbulence gives cloud banks instead of uniform speckle.
 field=np.zeros((sh,w))
 for rows,cols,gain in [(5,9,.52),(13,23,.28),(35,65,.14),(85,160,.06)]:
  noise=Image.fromarray(rng.integers(0,256,(rows,cols),dtype=np.uint8)).resize((w,sh),Image.Resampling.BICUBIC)
  field+=np.asarray(noise,float)/255*gain
 yy=np.clip(Y+(np.sin(X/w*11)*18).astype(int),0,sh-1);field=field[yy,X]
 dist=((xn-mx)/.22)**2+((yn-my)/.14)**2
 near=np.exp(-dist);density=np.clip((field-.36)*2.7,0,1)
 base=np.zeros((sh,w,3))+np.array([79,84,117]);base+=((yn/cfg['horizon'])*20)[:,:,None]
 dark=np.array([34,49,74]);base=base*(1-density[:,:,None]*.68)+dark*density[:,:,None]*.68
 base+=near[:,:,None]*np.array([32,37,32])
 # Patchy silver lining follows density gradients on moon-facing cloud edges.
 gy,gx=np.gradient(field);edge=np.clip((np.abs(gx)+np.abs(gy))*95,0,1)*near
 rim=edge*np.clip(1-abs(density-.4)*2,0,1)
 base=base*(1-rim[:,:,None]*.48)+np.array([174,204,201])*rim[:,:,None]*.48
 canvas=Image.fromarray(base.clip(0,255).astype('uint8'))
 for j in range(13500):
  x=r.randrange(w);y=r.randrange(sh);c=base[y,x]+r.uniform(-10,12);col='#%02x%02x%02x'%tuple(np.clip(c,0,255).astype(int))
  oil_dab(canvas,x,y,r.uniform(3,17),r.uniform(1,5),col,r.uniform(-.65,.1),r)
 # Broken silver-green scumbling follows cloud gradients, not a uniform star field.
 shimmer=style.get('sky_shimmer',{});pal=style['palette']['sky_shimmer']
 for j in range(shimmer.get('count',6500)):
  x=r.randrange(w);y=r.randrange(sh)
  strength=float(edge[y,x])+.2*float(abs(gx[y,x])+abs(gy[y,x]))*70
  if strength<shimmer.get('edge_threshold',.18) or r.random()>min(.9,strength):continue
  if (x-mx*w)**2+(y-my*h)**2<(cfg['moon_radius']*w*1.2)**2:continue
  color=pal[r.randrange(2,6)] if near[y,x]>.40 else pal[r.randrange(0,3)]
  oil_dab(canvas,x,y,r.uniform(1.2,5.5),r.uniform(.7,2.1),color,r.uniform(-.85,-.1),r)
  if j%9==0:
   broken_wave(canvas,x,y,r.uniform(5,12),.7,color,r,135)
 # Moonlight scatters through mist in nested, restrained luminous layers.
 a=np.asarray(canvas,float)
 rad=cfg['moon_radius']*w
 rr=((X-mx*w)**2+(Y-my*h)**2)**.5
 for spread,gain in [(rad*3.8,.13),(rad*1.8,.21),(rad*.9,.22)]:
  halo=np.exp(-(rr/spread)**2)*gain
  a=a*(1-halo[:,:,None])+np.array([224,233,213])*halo[:,:,None]
 canvas=Image.fromarray(a.clip(0,255).astype('uint8'));d=ImageDraw.Draw(canvas)
 d.ellipse((mx*w-rad,my*h-rad,mx*w+rad,my*h+rad),fill='#ecefda')
 for j in range(130):
  dx=r.uniform(-rad,rad);dy=r.uniform(-rad,rad)
  if dx*dx+dy*dy<rad*rad*.82:
   oil_dab(canvas,mx*w+dx,my*h+dy,r.uniform(2,6),r.uniform(1,3),r.choice(['#d7e3d8','#e6eada','#f4f2df']),-.4,r)
 # A translucent wisp crosses only the upper limb, leaving the bright disk readable.
 veil=Image.new('RGBA',canvas.size);vd=ImageDraw.Draw(veil)
 for j in range(90):
  x=mx*w+r.uniform(-rad*2.8,rad*2.7);y=my*h-rad*.65+math.sin((x-mx*w)/45)*5+r.uniform(-5,5)
  vd.line([(x,y),(x+r.uniform(8,26),y-2)],fill=(111,140,155,r.randint(15,45)),width=r.randint(1,4))
 canvas.paste(veil,(0,0),veil);im.paste(canvas,(0,0));return im


def detail_flecks(im,cfg,style):
 import random
 r=random.Random(946);w,h=im.size;hz=cfg['horizon'];settings=style['detail_flecks']
 # Small clustered impasto chips, sparse dark intervals and perspective scaling.
 clusters=[(r.random(),r.uniform(hz+.025,.99)) for _ in range(105)]
 for j in range(settings['water_count']):
  cx,cy=r.choice(clusters);dep=(cy-hz)/(1-hz)
  x=cx+r.gauss(0,.006+dep*.012);y=cy+r.gauss(0,.0015+dep*.004)
  if not 0<x<1 or not hz<y<1:continue
  col=r.choice(style['palette']['water_flecks']);size=r.uniform(.8,1.7+dep*3.3)
  oil_dab(im,x*w,y*h,size*r.uniform(.8,1.8),size*.65,col,r.uniform(-.6,.4),r)
 for box in cfg.get('shore_detail_regions',[]):
  x0,y0,x1,y1=box
  for j in range(settings['shore_count']):
   x=r.uniform(x0,x1);y=r.uniform(y0,y1)
   if r.random()<.2:continue
   oil_dab(im,x*w,y*h,r.uniform(1.5,4.5),r.uniform(1,3),r.choice(style['palette']['shore_flecks']),r.uniform(-1.4,1.4),r)
 return im
