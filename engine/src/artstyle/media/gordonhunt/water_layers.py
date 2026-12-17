"""Grouped round acrylic deposits with dark seams and dry body overpainting.

Uses style colors and authored region masks, never source-image pixels. This is
a phenomenological painting planner, not a measured pigment optics solver.
"""
import math
import numpy as np
from .acrylic import deposit
from ..acrylic_process import film_for

def paint_water_layers(image,node,style,rng,origin,mask):
    ys,xs=np.nonzero(np.asarray(mask));scale=image.width/680
    if not len(xs):return
    x0,y0=origin
    model=style.get('measured_families',{}).get(node['role'])
    # Honor explicitly bound reference palettes too.
    if model and not style.get('_color_model'):
        colors=np.asarray(model['rgb'],float);weights=np.asarray(model['weights'],float)
    else:
        colors=np.asarray([style['palette'][k] for k in style.get('families',{}).get(node['role'],[node['role']])],float)
        weights=np.ones(len(colors))
    values=colors@np.array([.2126,.7152,.0722]);order=np.argsort(values)
    dark=order[:max(1,len(order)//3)]
    body=order[max(0,len(order)//3):max(1,int(len(order)*.9))]
    def color(ids):return colors[rng.choices(list(ids),weights=weights[ids])[0]]
    def point():
        i=rng.randrange(len(xs));return float(xs[i]+x0),float(ys[i]+y0)
    def inside(x,y):
        ix,iy=int(x-x0),int(y-y0)
        return 0<=ix<mask.width and 0<=iy<mask.height and mask.getpixel((ix,iy))>0
    budget=node.get('stroke_budget',11000)
    if not math.isfinite(budget) or budget<0:raise ValueError('stroke_budget must be finite and nonnegative')
    coverage=node.get('coverage',2.4)
    if coverage==0 or budget==0:return
    count=max(1,round(len(xs)/(1000*scale*scale)*coverage/1.7*budget/11000))
    alpha=node.get('alpha',255)
    film=film_for(image);film.begin_layer(5,0)
    # Related broad colors travel together across the region.
    for _ in range(count):
        x,y=point();paint=color(body)
        for j in range(7):
            xx=x+rng.gauss(0,22*scale);yy=y+rng.gauss(0,18*scale)
            if not inside(xx,yy):continue
            diameter=rng.uniform(12,24)*scale
            deposit(image,xx,yy,diameter,diameter*rng.uniform(.86,1.08),rng.uniform(-.4,.4),paint,rng,alpha,footprint='dry')
    film.begin_layer(5,0)
    for _ in range(count):
        x,y=point();shadow=color(dark);paint=color(body)
        # A connected dark group is laid first; brighter round contacts partially
        # cover its interior, retaining irregular seams and open ends.
        angle=rng.uniform(-.4,.4)
        centers=[]
        for j in range(rng.randint(3,6)):
            xx=x+rng.gauss(0,15*scale);yy=y+rng.gauss(0,12*scale)
            if not inside(xx,yy):continue
            diameter=rng.uniform(7,14)*scale
            centers.append((xx,yy,diameter))
            deposit(image,xx,yy,diameter,diameter*rng.uniform(.86,1.1),angle,shadow,rng,alpha)
        # Independently placed overpainting avoids a repeated dark crescent
        # around every dab, which would falsely suggest raised shiny beads.
        for j in range(rng.randint(3,6)):
            xx=x+rng.gauss(0,14*scale);yy=y+rng.gauss(0,12*scale)
            diameter=rng.uniform(9,17)*scale
            if not inside(xx,yy):continue
            deposit(image,xx,yy,diameter*.85,diameter*rng.uniform(.74,.88),angle,paint,rng,alpha,footprint='dry')
