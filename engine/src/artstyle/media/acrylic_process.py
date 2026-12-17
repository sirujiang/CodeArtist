"""Subject-independent acrylic film and staged painting decisions.

Phenomenological model, not measured pigment spectra or fluid dynamics.
Dry-time units are normalized process steps, not seconds.
Sources: PBS Landscape Artist of the Year S2E4 (Gordon Hunt, dark to light);
GOLDEN OPEN Acrylic Colors and Color Mixing Guide (wet/dry layer distinction).
"""
import math
import numpy as np
from .canvas_support import CanvasSupport

class AcrylicFilm:
    def __init__(self,size):
        shape=(size[1],size[0])
        self.support=CanvasSupport(size)
        self.wet=np.zeros(shape,dtype=np.float32)
        self.painted_at=np.zeros(shape,dtype=np.float32)
        self.load=np.zeros(shape,dtype=np.float32)
        self.clock=0.;self.incoming_wetness=.15;self.layers=0;self.dabs=0
    def begin_layer(self,dry_time=2.,wetness=.15):
        if not math.isfinite(dry_time) or dry_time<0:raise ValueError('dry_time must be finite and nonnegative')
        if not math.isfinite(wetness) or not 0<=wetness<=1:raise ValueError('wetness must be in [0,1]')
        self.clock+=dry_time;self.incoming_wetness=wetness;self.layers+=1
    def composite(self,under,color,opacity,box):
        x0,y0,x1,y1=box;sl=np.s_[y0:y1,x0:x1]
        opacity=np.clip(opacity,0,1)
        wet=self.wet[sl]*np.exp(-(self.clock-self.painted_at[sl]))
        pickup=np.clip(wet*self.incoming_wetness*.45,0,.45)*opacity
        # Absorbance interpolation approximates wet pigment pickup. It is NOT
        # Kubelka-Munk: spectral scattering data are not available here.
        mixed=np.exp(np.log(np.maximum(color,1))*(1-pickup[:,:,None])+np.log(np.maximum(under,1))*pickup[:,:,None])
        # A filled tooth retains opaque paint; a first dry pass skips more.
        retention=self.support.contact(box,self.load[sl])
        a=opacity*retention
        result=under*(1-a[:,:,None])+mixed*a[:,:,None]
        touched=opacity>1e-5
        self.wet[sl]=np.where(touched,wet*(1-opacity)+self.incoming_wetness*opacity,self.wet[sl])
        self.painted_at[sl]=np.where(touched,self.clock,self.painted_at[sl])
        self.load[sl]=np.minimum(4,self.load[sl]+opacity*.25)
        self.dabs+=1
        return result

def film_for(image):
    film=getattr(image,'_acrylic_film',None)
    if film is None:
        film=AcrylicFilm(image.size);image._acrylic_film=film
    return film

def luminance(rgb):return .2126*rgb[0]+.7152*rgb[1]+.0722*rgb[2]

def stage_palette(style,family,stage):
    colors=sorted((tuple(style['palette'][k]) for k in family),key=luminance)
    if len(colors)==1:return colors
    # Preserve hue diversity within overlapping value bands.
    if stage==0:return colors[:max(1,math.ceil(len(colors)*.6))]
    if stage==1:return colors
    return colors[max(0,len(colors)//3):]

def needs_mark(current,paint,stage):
    if stage<2:return True
    # Refinement responds to existing paint; avoid redundant texture stamping.
    delta=sum((a-b)**2 for a,b in zip(current,paint))**.5
    return delta>=8 and luminance(paint)>=luminance(current)-18


def lay_in_polygon(image,points,color,alpha,*,feather=None):
    """Broad underpainting shares the same film history as individual dabs."""
    from PIL import Image,ImageDraw,ImageFilter
    mask=Image.new('L',image.size);ImageDraw.Draw(mask).polygon(points,fill=255)
    initial=mask.getbbox()
    if feather is None and initial and (initial[2]-initial[0])*(initial[3]-initial[1])>image.width*image.height*.03:
        # Large color masses have worked, soft paint boundaries; small silhouettes stay legible.
        mask=mask.filter(ImageFilter.GaussianBlur(image.width/680*8))
    elif feather is not None and feather>0:
        mask=mask.filter(ImageFilter.GaussianBlur(feather))
    box=mask.getbbox()
    if box is None:return
    under=np.asarray(image.crop(box),dtype=float)
    opacity=np.asarray(mask.crop(box),dtype=float)/255*(alpha/255)
    paint=np.broadcast_to(np.asarray(color,dtype=float),under.shape)
    out=film_for(image).composite(under,paint,opacity,box)
    image.paste(Image.fromarray(np.uint8(np.clip(out,0,255))),box[:2])
