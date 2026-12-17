"""Object-local decorative marks, mapped to a four-corner surface.
Corners are TL, TR, BR, BL in normalized canvas coordinates. Stable cell
seeds keep motifs attached to an object as its geometry moves.
"""
import math,random
from .marks import stroke
from ...core.contracts import seed_for

def paint(im, options, style, seed):
 q=options['pattern_surface'];rows=options.get('rows',4);cols=options.get('cols',7)
 scale=options.get('motif_scale',.8);jitter=options.get('motif_jitter',.12)
 coverage=options.get('motif_coverage',1);motif=options.get('motif','rose')
 primary=options.get('motif_primary','rose' if motif=='rose' else 'quilt_scroll')
 secondary=options.get('motif_secondary','leaf');pal=style['palette']
 def xy(u,v):
  return tuple(((1-u)*(1-v)*q[0][k]+u*(1-v)*q[1][k]+u*v*q[2][k]+(1-u)*v*q[3][k])*im.size[k] for k in (0,1))
 def mark(u,v,du,dv,width,color,r):
  a=xy(u-du/2,v-dv/2);b=xy(u+du/2,v+dv/2)
  c=xy(u,v);edge=xy(u+width,v)
  stroke(im,*c,max(1,math.dist(a,b)),max(1,math.dist(c,edge)),r.choice(pal[color]),math.atan2(b[1]-a[1],b[0]-a[0]),r,220)
 for row in range(rows):
  for col in range(cols):
   r=random.Random(seed_for(seed,f'cell/{row}/{col}'))
   if r.random()>coverage:continue
   u=(col+.5+r.uniform(-jitter,jitter))/cols;v=(row+.5+r.uniform(-jitter,jitter))/rows
   sx=scale/cols;sy=scale/rows
   if motif=='rose':
    # Several open petal clusters with two accompanying leaves.
    phase=r.uniform(-.6,.6)
    for k in range(5):
     a=phase+k*math.tau/5
     mark(u+math.cos(a)*sx*.14,v+math.sin(a)*sy*.14,math.cos(a+.8)*sx*.26,math.sin(a+.8)*sy*.26,sx*.13,primary,r)
    for sign in (-1,1):mark(u+sign*sx*.28,v+sy*.23,sign*sx*.25,sy*.2,sx*.09,secondary,r)
   elif motif=='scroll':
    direction=r.choice((-1,1));phase=r.uniform(-.4,.4)
    pts=[]
    for k in range(30):
     t=k/29;a=phase+direction*t*math.tau*1.08;rad=.12+.88*t
     pts.append((u+math.cos(a)*sx*.43*rad,v+math.sin(a)*sy*.43*rad))
    if options.get('_continuous'):
     from PIL import ImageDraw
     line=[xy(*point) for point in pts]
     width=max(1,round(math.dist(xy(u,v),xy(u+sx*.035,v))))
     ImageDraw.Draw(im).line(line,fill=r.choice(pal[primary]),width=width,joint='curve')
     continue
    for a,b in zip(pts,pts[1:]):
     if r.random()<.07 and not options.get('_continuous'):continue
     mark((a[0]+b[0])/2,(a[1]+b[1])/2,b[0]-a[0],b[1]-a[1],sx*.08,primary,r)
   else:
    mark(u,v,sx*.6,0,sx*.07,primary,r)
