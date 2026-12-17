"""Style-owned detail enrichment on a shared native painting surface.

Content supplies bounds, density and protected regions. Reference-specific providers
supply motif geometry, pigment identities and native deposition operations.
"""
import importlib,hashlib
import numpy as np
from ..api import describe


def describe_detail_enrichment(style):
    capability=describe(style).get('capabilities',{}).get('detail_enrichment')
    return dict(supported=capability is not None,**(capability or {}))


def enrich_surface(painter,*,bounds,id='surface/details',density=1.,protected_regions=()):
    """Append reference details. Bounds/protected rectangles use 1000 x 562.5 units.

Call between base painting and functional foreground marks. Existing operations
are left unchanged. Density is deterministic; unsupported styles fail explicitly.
"""
    p=painter;cap=describe_detail_enrichment(p.style)
    if not cap['supported']:raise ValueError('No reviewed detail provider for '+p.style)
    if len(bounds)!=4 or not (bounds[0]<bounds[2] and bounds[1]<bounds[3]):raise ValueError('Invalid detail bounds')
    if not 0<=density<=1:raise ValueError('Detail density must be in [0,1]')
    x0,y0,x1,y1=bounds;x=(x0+x1)/2;y=(y0+y1)/2
    start=len(p.ops);oldcam=p.camera;p.camera=(1,0,0)
    try:importlib.import_module(cap['provider']).build(p,x,y,76)
    finally:p.camera=oldcam
    added=p.ops[start:];del p.ops[start:];sx=(x1-x0)/152;sy=(y1-y0)/152;kept=[]
    for op in added:
        suffix=op['id'].split('detail/',1)[-1];op['id']=id+'/'+suffix
        score=int.from_bytes(hashlib.sha256(op['id'].encode()).digest()[:4],'little')/2**32
        if score>=density:continue
        q=np.asarray(op['points'],float)*[1000,562.5];q=(q-[x,y])*[sx,sy]+[x,y]
        lo=q.min(axis=0);hi=q.max(axis=0)
        if any(lo[0]<b[2] and hi[0]>b[0] and lo[1]<b[3] and hi[1]>b[1] for b in protected_regions):continue
        q=np.clip(q,[x0,y0],[x1,y1]);op['points']=(q/[1000,562.5]).tolist()
        if 'width' in op:op['width']*=min(sx,sy)
        kept.append(op)
    p.ops.extend(kept)
    return dict(style=p.style,provider=cap['provider'],reference_features=cap['reference_features'],bounds=list(bounds),density=density,protected_regions=list(protected_regions),added_operations=len(kept),base_operations_unchanged=True,raster_overlay=False)
