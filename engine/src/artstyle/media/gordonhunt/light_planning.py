"""Plan matte light-bearing brush gestures from an authored light region.

Implements dark-to-light value grouping and local contrast feedback, inspired by
Gordon Hunt's explanation in PBS Landscape Artist of the Year S2E4. This is an
engineering interpretation, not an assertion of his exact brush procedure.
No scene motifs, reference pixels, canvas-fixed hotspots, or luminous sprites.
"""
from dataclasses import dataclass
import math
import numpy as np
from ..region_support import stable_marks
from ..acrylic_process import luminance

@dataclass(frozen=True)
class LightStroke:
    x:float
    y:float
    length:float
    width:float
    angle:float
    color:tuple
    stage:int
    seed:int

def plan(image,mask,origin,node,style,seed):
    occupancy=np.asarray(mask)>0;ys,xs=np.nonzero(occupancy)
    if not len(xs):return []
    palette=[tuple(style['palette'][node['role']]),tuple(style['palette'][node.get('shoulder','paleCyan')])]
    if 'core' in node:palette.append(tuple(style['palette'][node['core']]))
    palette=sorted(set(palette),key=luminance)
    top=occupancy.argmax(axis=0);bottom=occupancy.shape[0]-1-occupancy[::-1].argmax(axis=0)
    scale=image.width/680;size=node.get('mark_size',5)*image.width/1440
    count=node.get('count',150)
    strength=node.get('light_strength',1.)
    fraction=node.get('highlight_fraction',.10)
    if not isinstance(count,int) or count<0:raise ValueError('count must be a nonnegative integer')
    if not math.isfinite(strength) or not 0<=strength<=1:raise ValueError('light_strength must be in [0,1]')
    if not math.isfinite(fraction) or not 0<=fraction<=1:raise ValueError('highlight_fraction must be in [0,1]')
    if not math.isfinite(size) or size<=0:raise ValueError('mark_size must be positive')
    x0,y0=origin;candidates=[];occupied=set()
    # A shared broad rhythm defines connected groups; stochasticity only varies
    # individual gestures inside those groups, not their tonal purpose.
    for x,y,r in stable_marks(xs,ys,mask.width,mask.height,count,seed,0,grid=64):
        ix,iy=int(x),int(y)
        if not 0<=ix<mask.width or not 0<=iy<mask.height or not occupancy[iy,ix]:continue
        depth=(iy-top[ix])/max(1,bottom[ix]-top[ix])
        envelope=math.sin(math.pi*(.08+.84*depth))**1.1
        rhythm=.55+.22*math.sin(x/(36*scale)+depth*5)+.20*math.sin(x/(15*scale)-depth*9)
        field=envelope*max(0,min(1,rhythm))*strength
        if r.random()>field:continue
        x+=x0;y+=y0
        cell=(int(x/max(1,size*.65)),int(y/max(1,size*.65)))
        if cell in occupied:continue
        occupied.add(cell)
        cx=min(image.width-1,max(0,int(x)));cy=min(image.height-1,max(0,int(y)))
        current=tuple(image.getpixel((cx,cy)))
        current_value=luminance(current);target_value=luminance(palette[-1])
        deficit=target_value-current_value
        if deficit<8:continue
        # Slightly larger, flatter color gestures do most of the work.
        length=size*r.uniform(1.3,2.25);width=size*r.uniform(.75,1.25)
        angle=node.get('angle',0)+.12*math.sin(x/(40*scale))+r.uniform(-.25,.25)
        candidates.append((field*max(0,deficit),x,y,length,width,angle,current,r.getrandbits(64)))
    ranked=sorted(range(len(candidates)),key=lambda i:candidates[i][0],reverse=True)
    # The brightest paint is reserved for selected marks, not a white core on each dab.
    accents=set(ranked[:int(len(ranked)*fraction)])
    result=[]
    for i,(score,x,y,length,width,angle,current,stroke_seed) in enumerate(candidates):
        stage=2 if i in accents else (1 if score>22 else 0)
        # The scene's main light pigment owns the hue. A brighter accent must
        # not turn an entire cyan field yellow after value sorting.
        pigment=palette[-1] if stage==2 else tuple(style['palette'][node['role']])
        if stage==0: pigment=tuple(style['palette'][node.get('shoulder',node['role'])])
        if stage<2:
            # Tonal bridge is a separately mixed opaque paint color, not glow.
            blend=.62 if stage==0 else .82
            pigment=tuple(round(a*(1-blend)+b*blend) for a,b in zip(current,pigment))
        result.append(LightStroke(x,y,length*(.78 if stage==2 else 1),width*(.8 if stage==2 else 1),angle,pigment,stage,stroke_seed))
    return sorted(result,key=lambda stroke:stroke.stage)
