"""Native oil medium with reusable patterned regions, no external resources."""
import random,math
import numpy as np
from PIL import Image,ImageDraw
from .backends import NativeBase
from ..core.contracts import seed_for
from ..core.geometry import ellipse_points, footprint

class HomelyOilBackend(NativeBase):
 def __init__(self,profile,size,seed):
  super().__init__(profile,size,seed)
  self.image=Image.new('RGB',size,self.style['ground'])
  self.style['_fast_video']=True
  families=dict(self.style['native_color_families'])
  # Palette fitting adds fit_N pigment keys to the bound profile.  Preserve the
  # homely-oil backend's multi-pigment behaviour by expanding each fitted key
  # into its observed neighbouring colours instead of treating it as one flat
  # swatch.
  model=self.style.get('_color_model') or profile.get('_color_model')
  if model:
   for i,item in enumerate(model['neighbors']):
    families['fit_'+str(i)]=['#%02x%02x%02x'%tuple(model['rgb'][j]) for j in item['indices']]
  self.medium=dict(self.style,palette=families)
  from ..media.garybunt.film import OilFilm
  self.oil_film=OilFilm(size,seed)
 def brush_node(self,op,points,pigment,angle):
  options=op.get('options',{})
  node=dict(points=points,palette=pigment,angle=angle,
            material=options.get('material','paint'),op_id=op['id'])
  if 'appearance' in op:
   node.update(semantic_routed=True,length=options['length'],width=options['width'])
  return node
 def apply(self,op):
  o=op.get('options',{});alpha=o.get('opacity',1)
  if not isinstance(alpha,(int,float)) or not math.isfinite(alpha) or not 0<=alpha<=1:raise ValueError('opacity must be in [0,1]')
  if 'layer_mode' in o:
   from ..media.garybunt.layers import MODES
   if o['layer_mode'] not in MODES:raise ValueError('Unknown oil layer mode')
   load=o.get('paint_load',1)
   if not isinstance(load,(int,float)) or not math.isfinite(load) or not 0<=load<=4:raise ValueError('paint_load must be finite in [0,4]')
   if o.get('pattern_surface') or o.get('pattern') or o.get('material')=='brush_mark' or 'glyph_weight' in op:raise ValueError('Oil layers require ordinary fill, ellipse or stroke geometry')
  elif 'paint_load' in o:raise ValueError('paint_load requires layer_mode')
  if alpha==0:return
  rng=random.Random(seed_for(self.seed,op['id']));role=self.pigment(op.get('pigment','primary'));pts=ellipse_points(op['box']) if op['kind']=='ellipse' else op['points'];xs,ys=zip(*pts)
  if 'glyph_weight' in op:
   from ..scene.typography import _mask
   box,mask=_mask(tuple(map(tuple,pts)),self.size,False)
   layer=self.image.copy();self.brush.paint_shape(layer,self.brush_node(op,pts,role,0),self.medium,rng)
   self.image.paste(layer.crop(box),box[:2],mask);return
  if 'pattern_surface' in o:
   from ..media.garybunt.surface_pattern import paint
   quad=o['pattern_surface']
   if not isinstance(quad,(list,tuple)) or len(quad)!=4 or any(not isinstance(pt,(list,tuple)) or len(pt)!=2 or any(not isinstance(v,(int,float)) or not math.isfinite(v) for v in pt) for pt in quad):raise ValueError('pattern_surface requires four finite xy pairs')
   # Reject collapsed, concave or self-intersecting quads.
   turns=[]
   for i in range(4):
    a,b,c=quad[i],quad[(i+1)%4],quad[(i+2)%4];turns.append((b[0]-a[0])*(c[1]-b[1])-(b[1]-a[1])*(c[0]-b[0]))
   if not (all(v>1e-10 for v in turns) or all(v< -1e-10 for v in turns)):raise ValueError('pattern_surface must be a convex nondegenerate quad')
   for key,default in [('rows',4),('cols',7)]:
    value=o.get(key,default)
    if type(value)!=int or not 1<=value<=64:raise ValueError(key+' must be integer 1..64')
   for key,default,lo,hi in [('motif_scale',.8,.05,2),('motif_jitter',.12,0,.45),('motif_coverage',1,0,1)]:
    value=o.get(key,default)
    if not isinstance(value,(int,float)) or not math.isfinite(value) or not lo<=value<=hi:raise ValueError('invalid '+key)
   if o.get('motif','rose') not in ('rose','scroll','dash'):raise ValueError('unknown motif')
   for key in ('motif_primary','motif_secondary'):
    if key in o and o[key] not in self.medium['palette']:raise ValueError('unknown motif pigment')
   layer=self.image.copy();paint(layer,dict(o,_continuous='appearance' in op),self.medium,seed_for(self.seed,op['id']))
   mask=Image.new('L',self.size);ImageDraw.Draw(mask).polygon([(x*self.size[0],y*self.size[1]) for x,y in pts],fill=round(alpha*255))
   surface=Image.new('L',self.size);ImageDraw.Draw(surface).polygon([(x*self.size[0],y*self.size[1]) for x,y in quad],fill=255)
   from PIL import ImageChops
   mask=ImageChops.multiply(mask,surface)
   for a,b,c,e in o.get('exclude',[]):ImageDraw.Draw(mask).rectangle((a*self.size[0],b*self.size[1],c*self.size[0],e*self.size[1]),fill=0)
   self.image.paste(layer,(0,0),mask);return
  if o.get('pattern'):
   if o['pattern'] not in ('rose_wallpaper','quilt_scroll'):raise ValueError('Unknown pattern')
   for k in ['rows','cols']:
    if k in o and (not isinstance(o[k],int) or not 1<=o[k]<=64):raise ValueError(k+' must be integer 1..64')
   layer=self.image.copy();n=dict(pattern=o['pattern'],region=(min(xs),min(ys),max(xs),max(ys)),exclude=o.get('exclude',[]),cols=o.get('cols',5),rows=o.get('rows',2))
   self.brush.paint_pattern(layer,n,self.medium,rng)
   mask=Image.new('L',self.size);d=ImageDraw.Draw(mask);d.polygon([(x*self.size[0],y*self.size[1]) for x,y in pts],fill=round(alpha*255))
   for a,b,c,e in o.get('exclude',[]):d.rectangle((a*self.size[0],b*self.size[1],c*self.size[0],e*self.size[1]),fill=0)
   self.image.paste(layer,(0,0),mask);return
  if o.get('material')=='brush_mark':
   le=o.get('length',8);wi=o.get('width',3)
   if any(not isinstance(v,(int,float)) or not math.isfinite(v) or v<=0 for v in (le,wi)):raise ValueError('positive length/width required')
   self.brush.stroke(self.image,(min(xs)+max(xs))*.5*self.size[0],(min(ys)+max(ys))*.5*self.size[1],le*self.size[0]/1100,wi*self.size[0]/1100,rng.choice(self.medium['palette'][role]),o.get('angle',0),rng,round(alpha*230));return
  if op['kind']=='stroke':pts=footprint(pts,self.size,op.get('width',2)*self.size[0]/1000,[1,1])
  if 'layer_mode' in o:
   from PIL import ImageColor
   color=np.mean([ImageColor.getrgb(c) for c in self.medium['palette'][role]],axis=0)
   self.oil_film.paint(self.image,pts,color,rng,o['layer_mode'],o.get('paint_load',1),alpha,o.get('angle',0))
   return
  # An opaque legacy shape covers earlier relief instead of inheriting it.
  if self.oil_film.operations:
   mask=Image.new('L',self.size);ImageDraw.Draw(mask).polygon([(x*self.size[0],y*self.size[1]) for x,y in pts],fill=255)
   self.oil_film.height*=1-alpha*np.asarray(mask,float)/255
  before=self.image.copy() if alpha<1 else None
  self.brush.paint_shape(self.image,self.brush_node(op,pts,role,o.get('angle',1.5)),self.medium,rng)
  if before is not None:self.image=Image.blend(before,self.image,alpha)
 def snapshot(self):
  a=np.asarray(self.image,float).copy();cfg=self.style['surface'];hh,ww=a.shape[:2];rng=np.random.default_rng(seed_for(self.seed,'canvas'))
  luminance=a@np.array([.2126,.7152,.0722]);a=luminance[:,:,None]+(a-luminance[:,:,None])*cfg['saturation']
  pigment=Image.fromarray(rng.integers(0,256,(max(1,hh//3),max(1,ww//3)),dtype=np.uint8)).resize((ww,hh),Image.Resampling.BILINEAR)
  yy,xx=np.mgrid[:hh,:ww];grain=rng.normal(0,cfg['fine_grain'],(hh,ww))+(np.asarray(pigment,float)-128)/40*cfg['pigment_grain']+(np.sin(xx*2.4)+np.sin(yy*2.2))*.5*cfg['weave']
  result=Image.fromarray((a+grain[:,:,None]).clip(0,255).astype('uint8'))
  return self.oil_film.render(result) if self.oil_film.operations else result
