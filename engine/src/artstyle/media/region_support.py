"""Local geometry and color-family transport for native painters, not a shader."""
import math
import random
import numpy as np
from PIL import Image, ImageDraw, ImageColor
from ..colors.fitting import mark_colors

_MASK64=(1<<64)-1


def _mix64(z):
    """SplitMix64 finalizer: cheap, deterministic per-mark stream seeding."""
    z=(z+0x9E3779B97F4A7C15)&_MASK64
    z=((z^(z>>30))*0xBF58476D1CE4E5B9)&_MASK64
    z=((z^(z>>27))*0x94D049BB133111EB)&_MASK64
    return z^(z>>31)


def coherent_rng(seed,stream,index):
    """Independent RNG stream for one mark, stable if other marks change."""
    return random.Random(_mix64((int(seed)&_MASK64)^(int(stream)*0x9E3779B97F4A7C15)^(int(index)*0xD1B54A32D192ED03)))


def stable_marks(xs,ys,width,height,count,seed,stream=0,grid=48):
    """Yield (x,y,rng) at coherent normalized positions inside a mask.

    Marks are assigned to a coarse grid in mask-bounding-box coordinates. The
    cell and visual noise for mark j depend only on (seed, stream, j), so small
    polygon deformation or translation does not reshuffle the whole field. This
    is the temporal-coherence path for native fill and sparkle deposition.
    """
    n=len(xs)
    if n==0 or count<=0:return
    grid=max(4,min(96,int(grid)))
    cells=np.full((grid,grid),-1,dtype=np.int64)
    cx=np.clip((np.asarray(xs,dtype=np.int64)*grid)//max(1,int(width)),0,grid-1)
    cy=np.clip((np.asarray(ys,dtype=np.int64)*grid)//max(1,int(height)),0,grid-1)
    cells[cy,cx]=np.arange(n)
    cw=width/grid;ch=height/grid
    for j in range(int(count)):
        r=coherent_rng(seed,stream,j)
        u=r.random();v=r.random()
        k=int(cells[min(grid-1,int(v*grid)),min(grid-1,int(u*grid))])
        # Four draws per mark regardless of occupancy keeps later indices stable.
        jx=(r.random()-.5)*cw;jy=(r.random()-.5)*ch
        if k<0:continue
        yield float(xs[k])+jx,float(ys[k])+jy,r

def control(node,name,default,lo,hi):
    v=node.get(name,default)
    if not isinstance(v,(int,float)) or not math.isfinite(v) or not lo<=v<=hi:
        raise ValueError(f'{name} must be finite in [{lo}, {hi}]')
    return v

def region(image,node,padding=0):
    w,h=image.size;xy=[(x*w,y*h) for x,y in node['points']]
    x0=max(0,math.floor(min(x for x,y in xy)-padding))
    y0=max(0,math.floor(min(y for x,y in xy)-padding))
    x1=min(w,math.ceil(max(x for x,y in xy)+padding)+1)
    y1=min(h,math.ceil(max(y for x,y in xy)+padding)+1)
    if x1<=x0 or y1<=y0:return None
    box=(x0,y0,x1,y1);mask=Image.new('L',(x1-x0,y1-y0))
    ImageDraw.Draw(mask).polygon([(x-x0,y-y0) for x,y in xy],fill=255)
    return box,mask

def colors(style,role):
    color=style['palette'][role]
    rgb=ImageColor.getrgb(color) if isinstance(color,str) else tuple(color)
    if '_color_model' in style:
        palette,weights=mark_colors(style,rgb)
        return rgb,[tuple(c) for c in palette],weights
    palette=style['native_color_families'].get(role,[color])
    return rgb,[ImageColor.getrgb(c) if isinstance(c,str) else tuple(c) for c in palette],None

def observed_colors(style,role):
    """Broader observed color variation inside a material, without RGB noise."""
    import numpy as np
    base,pal,weights=colors(style,role)
    model=style.get('_color_model')
    if not model:return base,pal,weights
    rgb=np.asarray(model['rgb'],float);lab=np.asarray(model['lab'],float)
    i=int(np.argmin(np.sum((rgb-base)**2,axis=1)))
    distance=np.linalg.norm(lab-lab[i],axis=1)
    ids=np.argsort(distance)[:7]
    weights=np.exp(-distance[ids]/13);weights/=weights.sum()
    return base,[tuple(map(int,rgb[j])) for j in ids],weights.tolist()
