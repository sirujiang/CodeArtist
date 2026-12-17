"""Bedroom oil study: broad scumbles over a lean coat on woven canvas.

A visual approximation from Bunt's bedroom references, not a chemical pigment
simulation. Thick paint + glazes on canvas is documented in his 2020 interview.
"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

# length, width, angular spread, pigment variation, body opacity, tooth visibility
RECIPES = {
 'wall': (44, 15, .25, .16, 110, .9),
 'sky': (48, 18, .35, .14, 95, .9),
 'wood': (40, 10, .18, .38, 155, .45),
 'floor': (44, 14, .25, .32, 140, .6),
 'cloth': (38, 16, .72, .20, 110, .48),
 'fur': (13, 7, .48, .28, 170, .25),
 'ceramic': (21, 13, .45, .24, 185, .2),
 'paint': (25, 14, .65, .30, 150, .5),
}
ALIASES = {'rose_wallpaper':'wall', 'furshade':'fur', 'pillow':'cloth',
 'quilt':'cloth', 'fabric':'cloth', 'linen':'cloth', 'cream':'cloth',
 'food':'paint', 'ground':'floor'}

def recipe_for(kind):
 return RECIPES.get(ALIASES.get(kind,kind), RECIPES['paint'])

def broad_mark(draw, x, y, length, width, angle, rgb, alpha, rng):
 """One loaded flat-brush footprint, with restrained uneven tips."""
 u,v=math.cos(angle),math.sin(angle)
 outline=[(-.50,-.32),(-.43,-.49),(.34,-.48),(.49,-.30),
          (.50,.31),(.38,.49),(-.36,.46),(-.49,.29)]
 pts=[]
 for a,b in outline:
  a+=rng.uniform(-.035,.035);b+=rng.uniform(-.04,.04)
  pts.append((x+u*a*length-v*b*width,y+v*a*length+u*b*width))
 draw.polygon(pts,fill=tuple(int(c) for c in rgb)+(int(alpha),))
 # A small number of pigment splits, not a comb of raised parallel hairs.
 if rng.random()<.30:
  offset=rng.uniform(-.28,.28)*width
  tint=tuple(int(np.clip(c+rng.uniform(-3,3),0,255)) for c in rgb)
  draw.line([(x-u*length*.34-v*offset,y-v*length*.34+u*offset),
             (x+u*length*.34-v*offset,y+v*length*.34+u*offset)],
            fill=tint+(max(1,int(alpha*.24)),),width=max(1,round(width*.08)))

def paint_oil(im,n,s,rng,kind,pigment):
 w,h=im.size
 mask=Image.new('L',im.size)
 ImageDraw.Draw(mask).polygon([(x*w,y*h) for x,y in n['points']],fill=255)
 bounds=mask.getbbox()
 if not bounds:return
 x0,y0,x1,y1=bounds;ww=x1-x0;hh=y1-y0
 from PIL import ImageColor
 pal=np.array([ImageColor.getrgb(c) for c in s['palette'][n['palette']]],float)
 base=pal.mean(axis=0)
 le,wi,spread,variation,opacity,tooth=recipe_for(kind)
 scale=max(.25,min(w,h)/720)
 le*=scale;wi*=scale
 if min(ww,hh)<wi:le=min(le,max(2,min(ww,hh)*2));wi=max(1,min(ww,hh)*.5)
 # A lean, slightly darker coat transmits a little of the actual underpainting.
 under=im.crop(bounds)
 coat=Image.new('RGB',(ww,hh),pigment(base,0,.01,-.025))
 layer=Image.blend(under,coat,.97)
 draw=ImageDraw.Draw(layer,'RGBA')
 count=max(5,int(ww*hh/max(1,le*wi)*2.2))
 direction=n.get('angle',1.5)
 for phase in range(2):
  factor=1.35 if phase==0 else .70
  for _ in range(min(18000,count)):
   x=rng.uniform(0,ww);y=rng.uniform(0,hh)
   angle=direction+rng.uniform(-spread,spread)
   chosen=pal[rng.randrange(len(pal))]
   rgb=base*(1-variation)+chosen*variation
   rgb=pigment(rgb,rng.uniform(-.006,.006),rng.uniform(-.015,.015),rng.uniform(-.018,.018))
   broad_mark(draw,x,y,le*factor*rng.uniform(.65,1.4),wi*factor*rng.uniform(.7,1.3),angle,rgb,opacity,rng)
 # Very thin unifying glaze; no automatic top-lit crest on every rectangle.
 layer=Image.blend(layer,Image.new('RGB',layer.size,tuple(base.astype(int))),.10)
 layer=layer.filter(ImageFilter.GaussianBlur(.35*scale))
 yy,xx=np.mgrid[y0:y1,x0:x1]
 # Shared canvas coordinates avoid resetting the weave at each object boundary.
 weave=(np.sin(xx*math.tau/(2.8*scale))*.55+
        np.sin(yy*math.tau/(3.2*scale))*.45)
 arr=np.asarray(layer,float)+weave[:,:,None]*tooth*1.5
 layer=Image.fromarray(np.clip(arr,0,255).astype('uint8'))
 # Keep the silhouette. Softening happens inside its mask, without fuzzy spill.
 local=mask.crop(bounds)
 softened=local.filter(ImageFilter.GaussianBlur(.45*scale))
 local=Image.fromarray(np.minimum(np.asarray(local),np.asarray(softened)))
 im.paste(layer,(x0,y0),local)
