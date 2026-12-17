"""Shared weighted glyph embedding for text and brands. No watch dependency.

Original-font weight = 1 - style_weight. Colors remain selected style pigments.
RGB media blend clean/native deposits; wet ink blends pigment/water state.
"""
from dataclasses import dataclass
from functools import lru_cache
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

# Small labels cannot absorb full native brushwork without losing their
# counters and strokes. Inside such glyphs we keep a clean pigment core while
# leaving the silhouette and edges fully native.
CORE_NATIVE_FACTOR=.30


def weight(value):
    if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(value) or not 0<=value<=1:
        raise ValueError('style_weight must be finite in [0,1]')
    return float(value)


def readability_core(pixels):
    """Core-preservation strength for a glyph height in output pixels.

    Large display lettering keeps the full requested native weight. Below about
    64 px the clean interior is progressively restored, reaching full strength at
    36 px. This is a readability guardrail, not a different brush algorithm.
    """
    return max(0.,min(1.,(64.-float(pixels))/28.))


def emit_glyph(p,points,color,*,id=None,readable=True,style_weight=None,core=0.):
    value=weight(style_weight if style_weight is not None else (getattr(p,'text_style_weight',.65) if readable else 1.))
    first=len(p.ops)
    p.poly(points,color,'lettering' if readable else 'detail',id=id)
    for op in p.ops[first:]:
        op['glyph_weight']=value
        if core and readable:op['glyph_core']=weight(core)


def _core_alpha(mask,strength):
    """Soft interior weight from a glyph mask; zero on the silhouette."""
    if strength<=0:return None
    soft=np.asarray(mask.filter(ImageFilter.GaussianBlur(1.0)),dtype=np.float32)/255
    hard=np.asarray(mask,dtype=np.float32)/255
    # Thin strokes peak below 1.0 after blur; normalise the interior, not the edge.
    return np.clip(soft*hard/.82,0,1)*float(strength)


@lru_cache(maxsize=512)
def _core_for(points,size,pixel,strength):
    """Reuse the same core mask across frames with unchanged glyph geometry."""
    _,mask=_mask(points,size,pixel)
    return _core_alpha(mask,strength)


def _core_blend(clean,native,base,value,box,core,native_factor=CORE_NATIVE_FACTOR):
    """Re-blend only the glyph core toward the clean deposit."""
    x0,y0,x1,y1=box
    clean_r=np.asarray(clean,dtype=float)[y0:y1,x0:x1]
    native_r=np.asarray(native,dtype=float)[y0:y1,x0:x1]
    base_r=np.asarray(base,dtype=float)[y0:y1,x0:x1].copy()
    c=core[...,None]
    v_core=value*(1-core*(1-native_factor))[...,None]
    target=clean_r*(1-v_core)+native_r*v_core
    base_r=base_r*(1-c)+target*c
    return base_r


@lru_cache(maxsize=512)
def _mask(points,size,pixel):
    w,h=size
    xs=[p[0]*w for p in points];ys=[p[1]*h for p in points]
    x0=max(0,math.floor(min(xs))-1);y0=max(0,math.floor(min(ys))-1)
    x1=min(w,math.ceil(max(xs))+2);y1=min(h,math.ceil(max(ys))+2)
    factor=1 if pixel else 4
    im=Image.new('L',((x1-x0)*factor,(y1-y0)*factor))
    ImageDraw.Draw(im).polygon([((x-x0)*factor,(y-y0)*factor) for x,y in zip(xs,ys)],fill=255)
    if factor!=1:im=im.resize((x1-x0,y1-y0),Image.Resampling.LANCZOS)
    return (x0,y0,x1,y1),im


def _ink_weighted(backend,op,value,core_strength=0.):
    if core_strength:
        # Ink state is global; reduce the native share so small calligraphic
        # labels retain a readable bound-pigment core. Silhouette stays native.
        value=value*(1-core_strength*(1-CORE_NATIVE_FACTOR))
    names=('state','red_state','tea_state')
    old={name:({field:getattr(getattr(backend,name),field).copy()
                for field in ('bound','mobile','water')} if getattr(backend,name) is not None else None)
         for name in names}
    if value:backend.apply(op)
    selected={'cinnabar':'red_state','tea':'tea_state'}.get(op.get('pigment'),'state')
    if getattr(backend,selected) is None:
        target=backend.brush.InkPainting(backend.size,backend.seed,tuple(backend.style['paper']))
        target.water=backend.state.water.copy()
        target.absorb=backend.state.absorb;target.tooth=backend.state.tooth
        setattr(backend,selected,target)
    box,mask=_mask(tuple(map(tuple,op['points'])),backend.size,False)
    x0,y0,x1,y1=box
    for name in names:
        state=getattr(backend,name)
        if state is None:continue
        prior=old[name]
        for field in ('bound','mobile','water'):
            native=getattr(state,field)
            clean=prior[field] if prior is not None else np.zeros_like(native)
            if name==selected and field=='bound':
                clean[y0:y1,x0:x1]+=np.asarray(mask,dtype=np.float32)/255*max(0.,op.get('options',{}).get('ink',1.8))*3
            setattr(state,field,clean*(1-value)+native*value)


def apply_weighted_glyph(backend,op):
    """Apply in scene order; later objects still occlude lettering normally."""
    value=weight(op['glyph_weight'])
    core_strength=weight(op['glyph_core']) if 'glyph_core' in op else 0.
    if value==1 and not core_strength:
        backend.apply(op);return
    if backend.profile['backend']=='ink':
        _ink_weighted(backend,op,value,core_strength);return
    pixel=backend.profile['backend']=='pixel'
    if hasattr(backend,'canvas') and isinstance(backend.canvas,np.ndarray):
        size=(backend.canvas.shape[1],backend.canvas.shape[0])
    else:size=backend.image.size
    points=tuple(map(tuple,op['points']))
    box,mask=_mask(points,size,pixel)
    rgb=np.asarray(backend.rgb(op.get('pigment','primary')),dtype=float)
    if rgb.ndim==2:rgb=rgb.mean(axis=0)  # Native pigment family, e.g. lorn.
    color=tuple(int(max(0,min(255,c))) for c in rgb)
    core=_core_for(points,size,pixel,core_strength) if core_strength else None
    settings = backend.profile.get('typography', {}).get('embedding')
    native_factor = settings['core_native_factor'] if settings else CORE_NATIVE_FACTOR
    textured = bool(settings and value > 0 and not pixel)
    if textured:
        from ..rendering.lettering import pigment_support
        x0,y0,x1,y1=box
        surface = backend.canvas if hasattr(backend,'canvas') and isinstance(backend.canvas,np.ndarray) else backend.image
        under=np.asarray(surface)[y0:y1,x0:x1]
        patch,contact=pigment_support(mask,color,under,settings,backend.seed,op['id'],value)
    if hasattr(backend,'canvas') and isinstance(backend.canvas,np.ndarray):
        clean=backend.canvas.copy();x0,y0,x1,y1=box
        if textured:
            alpha=np.asarray(contact,float)[...,None]/255
            clean[y0:y1,x0:x1]=clean[y0:y1,x0:x1]*(1-alpha)+np.asarray(patch)*alpha
        else:
            alpha=np.asarray(mask,dtype=float)[...,None]/255
            clean[y0:y1,x0:x1]=clean[y0:y1,x0:x1]*(1-alpha)+np.asarray(color)*alpha
        if value:backend.apply(op)
        base=clean*(1-value)+backend.canvas*value
        if core is not None:base[y0:y1,x0:x1]=_core_blend(clean,backend.canvas,base,value,box,core,native_factor)
        backend.canvas[:]=base
    else:
        clean=backend.image.copy()
        if textured:
            clean.paste(patch,box[:2],contact)
        else:
            clean.paste(Image.new('RGB',mask.size,color),box[:2],mask)
        if value:backend.apply(op)
        base=Image.blend(clean,backend.image,value) if value else clean
        if core is not None:
            arr=np.asarray(base,dtype=float).copy();x0,y0,x1,y1=box
            arr[y0:y1,x0:x1]=_core_blend(clean,backend.image,base,value,box,core,native_factor)
            base=Image.fromarray(np.clip(arr,0,255).astype('uint8'))
        backend.image=base


def trace_mask(mask):
    """Geometry-only tracing of supplied glyphs; keeps counters via bridges."""
    from ..core.cv import extract_outer_with_holes
    a=np.pad(np.asarray(mask.resize((mask.width*4,mask.height*4),Image.Resampling.NEAREST)),4)
    out=[]
    for pts,holes in extract_outer_with_holes(a,simplify_eps=None):
        for hole in holes:
            if len(hole)>=3:
                ia,ib=min(((ia,ib) for ia in range(len(pts)) for ib in range(len(hole))),key=lambda q:sum((pts[q[0]][j]-hole[q[1]][j])**2 for j in (0,1)))
                pts=pts[:ia+1]+hole[ib:]+hole[:ib]+[hole[ib],pts[ia]]+pts[ia+1:]
        out.append([[(x-4)/(mask.width*4),(y-4)/(mask.height*4)] for x,y in pts])
    return out


@dataclass(frozen=True)
class GlyphAsset:
    aspect: float
    paths: tuple

    def draw(self,p,bounds,*,color='dark',id='glyph',style_weight=None,readable=True,screen_space=False):
        x,y,w,h=bounds
        if w<=0 or h<=0:raise ValueError('Glyph bounds require positive dimensions')
        sx,sy=p.size[0]/1000,p.size[1]/562.5
        w=min(w,h*sy*self.aspect/sx);h=w*sx/self.aspect/sy
        camera=p.camera
        if screen_space:p.camera=(1,0,0)
        try:
            for i,pts in enumerate(self.paths):
                emit_glyph(p,[[x+u*w,y+v*h] for u,v in pts],color,id=f'{id}/{i}',readable=readable,style_weight=style_weight)
        finally:p.camera=camera


@lru_cache(maxsize=1)
def codeartist_glyph():
    data=json.loads((Path(__file__).resolve().parents[1]/'assets/codeartist_logo.json').read_text(encoding='utf-8'))
    return GlyphAsset(data['aspect'],tuple(tuple(tuple(pt) for pt in path) for path in data['paths']))


@lru_cache(maxsize=32)
def _load_asset(path,mtime_ns,size,mode):
    with Image.open(path) as source:
        if mode=='alpha':
            if 'A' not in source.getbands():raise ValueError('Logo alpha mode requires an alpha channel')
            mask=source.getchannel('A')
        elif mode in ('dark','light'):
            gray=np.asarray(source.convert('L'))
            mask=Image.fromarray(((gray<128) if mode=='dark' else (gray>=128)).astype('uint8')*255)
        else:raise ValueError('Unknown logo mask_mode')
        bounds=mask.getbbox()
        if bounds is None:raise ValueError('Logo mask is empty')
        mask=mask.crop(bounds)
        return GlyphAsset(mask.width/mask.height,tuple(tuple(tuple(pt) for pt in path) for path in trace_mask(mask)))


class Logo:
    """Cached custom asset, or packaged CodeArtist glyph when path is omitted."""
    def __init__(self,path=None,*,mask_mode='dark',box=(775,20,205,55),color='dark',readable=True,style_weight=None,id='workflow/logo'):
        if path is None:self.asset=codeartist_glyph()
        else:
            path=Path(path).resolve();stat=path.stat()
            self.asset=_load_asset(str(path),stat.st_mtime_ns,stat.st_size,mask_mode)
        if style_weight is not None:weight(style_weight)
        self.box,self.color,self.readable,self.style_weight,self.id=box,color,readable,style_weight,id
        self.paths,self.aspect=self.asset.paths,self.asset.aspect

    def draw(self,painter):
        self.asset.draw(painter,self.box,color=self.color,id=self.id,readable=self.readable,
                        style_weight=self.style_weight,screen_space=True)


class CodeArtistLogo(Logo):
    """Built-in brand only; no source image path and no clock/watch functionality."""
    def __init__(self,**kwargs):super().__init__(None,**kwargs)


def cache_info():
    return {'builtin':codeartist_glyph.cache_info()._asdict(),
            'custom_assets':_load_asset.cache_info()._asdict(),'glyph_masks':_mask.cache_info()._asdict()}
