"""Semantic form compilation. Each provider owns its topology and mark layout.

Shared code supplies coordinates, deterministic seeds and canvas clipping only.
No common silhouette mask is imposed on the native painter's output.
"""
import math,random,copy
import numpy as np
from ..core.contracts import seed_for, CapabilityError

TAU=math.tau
def arc(cx,cy,rx,ry,a,b,n=35):
    return [[cx+rx*math.cos(t),cy+ry*math.sin(t)] for t in np.linspace(a,b,n)]

def clip(points):
    out=points
    for axis,bound,sign in [(0,0,1),(0,1,-1),(1,0,1),(1,1,-1)]:
        src=out;out=[]
        if not src:break
        a=src[-1]
        for b in src:
            ai=sign*(a[axis]-bound)>=0;bi=sign*(b[axis]-bound)>=0
            if ai!=bi:
                t=(bound-a[axis])/(b[axis]-a[axis]);q=[a[j]+t*(b[j]-a[j]) for j in (0,1)];q[axis]=bound;out.append(q)
            if bi:out.append(b)
            a=b
    return out

class Builder:
    def __init__(self,spec,size,seed):
        self.spec=spec;self.size=size;self.rng=random.Random(seed_for(seed,spec['id']));self.ops=[]
        self.colors=spec['pigments'];self.box=spec.get('box',[0,0,1,1]);self.rotation=spec.get('rotation',0)
    def xy(self,points):
        x0,y0,x1,y1=self.box;w,h=self.size;a=math.radians(self.rotation);c,s=math.cos(a),math.sin(a)
        return [[(x0+x1)/2+((x-.5)*(x1-x0)*w*c-(y-.5)*(y1-y0)*h*s)/w,
                 (y0+y1)/2+((x-.5)*(x1-x0)*w*s+(y-.5)*(y1-y0)*h*c)/h] for x,y in points]
    def fill(self,name,points,color='base',**options):
        pts=clip(self.xy(points))
        if len(pts)>=3:self.ops.append(dict(id=self.spec['id']+'/'+name,kind='fill',points=pts,pigment=self.colors[color],options=options))
    def stroke(self,name,points,width,color='base',pressure=None,**options):
        # Only canvas-boundary clipping; native wet/paint edges remain unconstrained.
        pts=self.xy(points);runs=[];run=[]
        for a,b in zip(pts,pts[1:]):
            t0,t1=0.,1.;dx=b[0]-a[0];dy=b[1]-a[1];valid=True
            for p,q in [(-dx,a[0]),(dx,1-a[0]),(-dy,a[1]),(dy,1-a[1])]:
                if abs(p)<1e-12:
                    if q<0:valid=False;break
                elif p<0:t0=max(t0,q/p)
                else:t1=min(t1,q/p)
            if not valid or t0>t1:
                if run:runs.append(run);run=[]
                continue
            aa=[min(1,max(0,a[j]+t0*(b[j]-a[j]))) for j in (0,1)];bb=[min(1,max(0,a[j]+t1*(b[j]-a[j]))) for j in (0,1)]
            if run and sum(abs(run[-1][j]-aa[j]) for j in (0,1))>1e-7:runs.append(run);run=[]
            if not run:run.append(aa)
            run.append(bb)
        if run:runs.append(run)
        for i,pts in enumerate(runs):
            op=dict(id=self.spec['id']+'/'+name+'/'+str(i),kind='stroke',points=pts,width=width,pigment=self.colors[color],options=options)
            if pressure is not None:op['pressure']=pressure
            self.ops.append(op)
    def dot(self,name,x,y,r,color,**opts):self.fill(name,arc(x,y,r,r,0,TAU,13),color,**opts)









_PROVIDERS = {}
def register_form_provider(style,provider):
    if style in _PROVIDERS:raise CapabilityError('Form provider already registered')
    if not callable(getattr(provider,'flow',None)) or not callable(getattr(provider,'citrus',None)):raise CapabilityError('Provider requires flow and citrus methods')
    _PROVIDERS[style]=provider

def compile_form(spec,style,*,size=(1440,810),seed=41):
    if style not in _PROVIDERS:raise CapabilityError('No semantic form provider for '+style)
    if spec.get('kind') not in ('flow','citrus'):raise CapabilityError('Unsupported semantic form')
    if not isinstance(spec.get('id'),str) or not spec['id']:raise CapabilityError('Stable form ID required')
    if not all(k in spec.get('pigments',{}) for k in ('base','light','accent','dark')):raise CapabilityError('Four pigment roles required')
    b=Builder(copy.deepcopy(spec),size,seed);getattr(_PROVIDERS[style],spec['kind'])(b)
    return b.ops

def describe_forms(style):
    if style not in _PROVIDERS:return {'supported':False,'forms':[]}
    return {'supported':True,'forms':['flow','citrus'],'provider':type(_PROVIDERS[style]).__name__,
            'status':'Experimental semantic reconstruction; not reference-fidelity certified.'}
