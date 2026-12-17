from PIL import Image,ImageDraw,ImageFilter,ImageColor
import numpy as np,random,math
from .color import load_style
from .layout import build_layout
from .brush import broken_wave,cloud_field,painted_shape,oil_dab,moonlit_clouds,detail_flecks

def render(scene,style=None,seed=62):
 cfg=build_layout(scene);w,h=cfg['size'];r=random.Random(seed);rng=np.random.default_rng(seed);s=style or load_style();hz=cfg['horizon'];Y,X=np.mgrid[:h,:w];yn=Y/h;xn=X/w
 field=cloud_field((w,h),rng);a=np.zeros((h,w,3))
 sky=np.array([ImageColor.getrgb(c) for c in s['palette']['sky']],float)
 q=np.clip(field*1.6-.25,0,.999)*(len(sky)-1);lo=q.astype(int);t=q-lo;a=sky[lo]*(1-t[:,:,None])+sky[np.minimum(lo+1,len(sky)-1)]*t[:,:,None]
 water=yn>=hz;depth=np.clip((yn-hz)/(1-hz),0,1)
 top=np.array([101,105,134]);bottom=np.array([20,62,78]);base=top[None,None,:]*(1-depth[:,:,None])+bottom[None,None,:]*depth[:,:,None]
 base+=(field[:,:,None]-.5)*25;a[water]=base[water]
 mx,my=cfg['moon'];halo=np.exp(-(((xn-mx)/.13)**2+((yn-my)/.10)**2))*.16
 a=a*(1-halo[:,:,None])+np.array([210,215,206])*halo[:,:,None]
 im=Image.fromarray(a.clip(0,255).astype('uint8'));d=ImageDraw.Draw(im)
 radius=cfg['moon_radius']*w;d.ellipse((mx*w-radius,my*h-radius,mx*w+radius,my*h+radius),fill='#e1e8d9')
 for j in range(100):
  xx=r.uniform(-1,1);yy=r.uniform(-1,1)
  if xx*xx+yy*yy<.8 and yy<.4:
   d.ellipse((mx*w+xx*radius,my*h+yy*radius,mx*w+xx*radius+2,my*h+yy*radius+2),fill=r.choice(['#b6cbc9','#cad9d1','#d6dfd5']))
 # Fine dry sky pigment, with brighter marks following cloud ridges.
 for j in range(21000):
  x=r.randrange(w);y=r.randrange(int(hz*h))
  if (x-mx*w)**2+(y-my*h)**2<radius**2:continue
  v=field[y,x];col=s['palette']['sky'][min(5,int(v*6))]
  if .55<v<.61 and r.random()<.3:col='#93b5bd'
  broken_wave(im,x,y,r.uniform(1,7),r.uniform(.5,1.4),col,r,75)
 im=moonlit_clouds(im,cfg,s)
 # Horizontal water strokes increase in length and depth toward the viewer.
 for j in range(8500):
  y=r.uniform(hz,1);dep=(y-hz)/(1-hz);x=r.random();length=r.uniform(3,12+dep*95)
  broken_wave(im,x*w,y*h,length,r.uniform(.8,2+dep*7),r.choice(s['palette']['sea']),r,r.randint(100,210))
 # Reflection follows a wandering widening column, interrupted by wave troughs.
 for j in range(1800):
  dep=r.random();y=hz+dep*(1-hz);center=mx+.025*math.sin(dep*13);spread=.012+dep*.11
  x=r.gauss(center,spread)
  if abs(x-center)>spread*2.1:continue
  band=math.sin(dep*175)+.5*math.sin(dep*313)
  if band<-.45 and r.random()<.9:continue
  edge=abs(x-center)/spread;pal=s['palette']['glint']
  col=r.choice(pal[:2] if edge>1 else pal)
  broken_wave(im,x*w,y*h,r.uniform(4,14+dep*60),r.uniform(1,2+dep*6),col,r,r.randint(145,240))
 # Isolated chips catch moonlight beyond the main reflection.
 for j in range(260):
  y=r.uniform(hz,1);x=r.random();dep=(y-hz)/(1-hz)
  broken_wave(im,x*w,y*h,r.uniform(1,4+dep*5),r.uniform(.6,1.8),r.choice(s['palette']['glint']),r,180)
 for cx,start,reach in cfg.get('warm_reflections',[]):
  for j in range(55):
   t=r.random();y=start+t*reach;x=r.gauss(cx,.003+t*.012)
   broken_wave(im,x*w,y*h,r.uniform(1,4+t*11),r.uniform(.7,2),r.choice(['#c89352','#e7ba6b','#8e725f','#f0d49b']),r,160)
 for lamp in cfg.get('colored_lamps',[]):
  cx,cy,role,scale,reach=lamp;pal=s['palette'][role]
  for j in range(18):
   t=r.random();x=r.gauss(cx,.001+t*.004);y=.351+t*reach
   broken_wave(im,x*w,y*h,r.uniform(1,4+t*5),r.uniform(.7,1.5),r.choice(pal),r,150)
 im=detail_flecks(im,dict(cfg,shore_detail_regions=[]),s)
 # Scene-supplied architecture shares the painterly surface treatment.
 for n in cfg.get('objects',[]):
  node=dict(n)
  if n.get('material'):node['colors']=s['palette'][n['material']]
  painted_shape(im,node,r)
 for light in cfg.get('lights',[]):
  x,y,rad=light;layer=Image.new('RGB',im.size);ld=ImageDraw.Draw(layer)
  ld.ellipse(((x-rad)*w,(y-rad)*h,(x+rad)*w,(y+rad)*h),fill='#d5a65b')
  glow=np.asarray(layer.filter(ImageFilter.GaussianBlur(rad*w*2)),float)
  im=Image.fromarray(np.clip(np.asarray(im,float)+glow*.85,0,255).astype('uint8'))
 for cx,cy,role,scale,reach in cfg.get('colored_lamps',[]):
  pal=s['palette'][role]
  oil_dab(im,cx*w,cy*h,scale*1.5,scale,r.choice(pal),1.3,r)
  oil_dab(im,cx*w-.4,cy*h-.6,max(1,scale*.45),max(1,scale*.35),pal[-1],.3,r)
 detail_style=dict(s);detail_style['detail_flecks']=dict(s['detail_flecks'],water_count=0)
 im=detail_flecks(im,cfg,detail_style)
 a=np.array(im,float);grain=rng.normal(0,1.6,(h,w));a+=grain[:,:,None]
 return Image.fromarray(a.clip(0,255).astype('uint8'))
