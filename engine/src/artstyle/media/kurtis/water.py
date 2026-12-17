"""Object-local moonlit water: native waves, silver glints, and fine chips."""
import math
import random
import numpy as np
from PIL import Image, ImageDraw, ImageColor
from .brush import broken_wave, cloud_field, oil_dab
from ..region_support import stable_marks


def paint_water(image, points, style, settings, seed):
    w,h=image.size
    mask=Image.new('L',image.size)
    ImageDraw.Draw(mask).polygon([(x*w,y*h) for x,y in points],fill=255)
    box=mask.getbbox()
    if not box:return
    x0,y0,x1,y1=box
    local=mask.crop(box);ys,xs=np.nonzero(np.asarray(local))
    if len(xs)<16:return
    area=len(xs)/(w*h);unit=w/1000
    layer=image.copy();palette=style['palette']
    sea=np.asarray([ImageColor.getrgb(c) for c in palette['sea']],float)
    yy=np.linspace(0,1,local.height)[:,None,None]
    # Original task: lavender-grey horizon grades into blue-green foreground.
    depth=yy[...,0]
    # Lavender distance, blue middle water, teal foreground: native pigments.
    stops=np.array([0,.45,1.])
    bands=np.stack([sea[5],sea[2],sea[6]*.72+sea[0]*.28])
    base=np.stack([np.interp(depth,stops,bands[:,c]) for c in range(3)],axis=-1)
    base=np.broadcast_to(base,(local.height,local.width,3)).copy()
    field=cloud_field((local.width,local.height),np.random.default_rng(seed))
    base+=(field[...,None]-.5)*25
    layer.paste(Image.fromarray(np.uint8(base.clip(0,255))),(x0,y0))
    density=settings['wave_density']*2.4
    for x,y,rng in stable_marks(xs,ys,local.width,local.height,max(8,round(area*density)),seed,0):
        depth=y/max(1,local.height)
        length=rng.uniform(3,12+depth*70)*unit
        breadth=rng.uniform(.6,1.2+depth*3.5)*unit
        colour=rng.choice(palette['sea'])
        broken_wave(layer,x+x0,y+y0,length,max(.35,breadth),colour,rng,rng.randint(100,195))
    # Restore the original task's widening, gently wandering light column.
    rng=random.Random(seed)
    anchor=settings.get('light_x')
    anchor=(x0+x1)/2 if anchor is None else anchor*w
    for row in range(0,local.height,max(1,round(unit*2))):
        depth=row/max(1,local.height-1)
        centre=anchor+math.sin(depth*13)*local.width*.025
        spread=(.018+.11*depth)*local.width
        # Overlapping horizontal paint connects the band; occasional troughs
        # interrupt its brightness without scattering it across the whole lake.
        bright=math.sin(depth*175)+.5*math.sin(depth*313) >= -.45
        for part in range(2):
            x=centre+rng.uniform(-.8,.8)*spread
            colour=palette['glint'][rng.randrange(2,5) if bright and part else rng.randrange(2)]
            length=spread*rng.uniform(.7,1.6)
            broken_wave(layer,x,y0+row,max(2,length),max(.55,unit*(1+depth*2)),colour,rng,155 if bright else 80)
    # Loaded strokes overlap the underlying ribbon, retaining the reference's
    # broken wave troughs without turning the reflection into parallel wires.
    for _ in range(max(40,round(area*settings['glint_density']))):
        depth=rng.random()
        centre=anchor+math.sin(depth*13)*local.width*.025
        spread=(.012+.11*depth)*local.width
        x=rng.gauss(centre,spread)
        if abs(x-centre)>spread*2.1:continue
        band=math.sin(depth*175)+.5*math.sin(depth*313)
        if band<-.45 and rng.random()<.9:continue
        family=palette['glint'][:2] if abs(x-centre)>spread else palette['glint']
        broken_wave(layer,x,y0+depth*local.height,rng.uniform(4,14+depth*60)*unit,
                    max(.5,rng.uniform(1,2+depth*4)*unit),rng.choice(family),rng,rng.randint(145,235))
    for _ in range(max(5,round(area*640*min(1,w*h/600000)))):
        x=rng.randrange(x0,x1);y=rng.randrange(y0,y1)
        depth=(y-y0)/max(1,local.height)
        size=rng.uniform(.8,1.7+depth*2)*unit
        oil_dab(layer,x,y,max(.8,size*1.5),max(.5,size*.65),rng.choice(palette['water_flecks']),rng.uniform(-.4,.2),rng)
    for source in settings.get('lights',[]):
        x=source['x']*w
        if not x0<=x<=x1 or source['y']*h>=y1:continue
        start=max(y0,source['y']*h)
        reach=min(y1-start,local.height*.48)
        family=palette.get(source['pigment'],palette['warm_reflection'])
        if source['pigment']=='gold':family=palette['warm_reflection']
        # Distant lamps leave broken, fading ribbons. Keep the same random
        # sequence for neighbouring reflections as the lights move.
        for j in range(55):
            depth=j/54
            xx=x+rng.gauss(0,(.003+depth*.012)*w)
            broken_wave(layer,xx,start+depth*reach,max(1,rng.uniform(1,4+depth*11)*unit),max(.4,rng.uniform(.7,2)*unit),rng.choice(family),rng,round(124 - 82*depth))
    image.paste(layer,(0,0),mask)
