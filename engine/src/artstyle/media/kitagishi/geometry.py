"""Validate normalized geometry, preserve drawing order, and apply coherent contour character."""
import math
def validate_scene(scene):
    if scene.get('schema')!='art.scene.v2': raise ValueError('Expected art.scene.v2')
    ids=[]
    for n in scene['nodes']:
        ids.append(n['id'])
        if n['kind'] not in ('polygon','ellipse','path','text'):raise ValueError(n['kind'])
        if not n.get('role'):raise ValueError('Missing pigment role')
        for p in n.get('points',[]):
            if any(not math.isfinite(v) for v in p):raise ValueError('Nonfinite geometry')
    if len(ids)!=len(set(ids)):raise ValueError('Duplicate IDs')
def contour(points,strength):
    out=[]
    for a,b in zip(points,points[1:]):
        for j in range(max(1,int(math.dist(a,b)/5))):
            t=j/max(1,int(math.dist(a,b)/5));x=a[0]+t*(b[0]-a[0]);y=a[1]+t*(b[1]-a[1])
            out.append((x+strength*math.sin(y*.028+x*.013),y+strength*math.sin(x*.024-y*.019)))
    return out+[points[-1]]

def round_corners(points,radius):
    """Local quadratic corner turns; curved edges and silhouettes stay intact."""
    points=[p for i,p in enumerate(points) if i==0 or math.dist(p,points[i-1])>1e-6]
    if len(points)>1 and points[0]==points[-1]:points=points[:-1]
    if len(points)<3:return []
    out=[]
    for i,b in enumerate(points):
        a=points[i-1];c=points[(i+1)%len(points)]
        ab=math.dist(a,b);bc=math.dist(b,c)
        if min(ab,bc)<1e-6:continue
        d=min(radius,ab*.35,bc*.35)
        p=(b[0]+(a[0]-b[0])*d/ab,b[1]+(a[1]-b[1])*d/ab)
        q=(b[0]+(c[0]-b[0])*d/bc,b[1]+(c[1]-b[1])*d/bc)
        for t in (0,.25,.5,.75,1):out.append(((1-t)**2*p[0]+2*(1-t)*t*b[0]+t*t*q[0],(1-t)**2*p[1]+2*(1-t)*t*b[1]+t*t*q[1]))
    return out
def soften_contour(points, size, style, detail=False):
    """Round local corners without eroding narrow features or canvas edges."""
    w,h=size
    if not points:return []
    xs,ys=zip(*points)
    # Background panels must meet the canvas edge without rounded gaps.
    full_bleed=min(xs)<=0 and max(xs)>=w and (min(ys)<=0 or max(ys)>=h)
    if full_bleed:return points+[points[0]]
    minor=min(max(xs)-min(xs),max(ys)-min(ys))
    radius=min(style.get('corner_radius',14)*w/1000,minor*.16)
    if detail:radius=min(radius,2*w/1000)
    rounded=round_corners(points,radius)
    if not rounded:return []
    strength=min(style['contour']*w/1000,minor*.025)
    if detail:strength*=.35
    return contour(rounded+[rounded[0]],strength)


def build_layout(scene,size,style):
    validate_scene(scene);w,h=size;out=[]
    for n in sorted(scene['nodes'],key=lambda n:n.get('z',0)):
        q=dict(n)
        if 'points' in n:
            p=[(x*w,y*h) for x,y in n['points']]
            if not p:continue
            if n['kind']=='polygon':
                p=soften_contour(p,size,style,n.get('_edge_detail',False))
                if not p:continue
            else:p=contour(p,style['contour']*w/1000)
            q['points']=p
        if 'box' in n:q['box']=[n['box'][0]*w,n['box'][1]*h,n['box'][2]*w,n['box'][3]*h]
        if 'at' in n:q['at']=(n['at'][0]*w,n['at'][1]*h)
        q['width_px']=max(1,n.get('width',.002)*min(size));out.append(q)
    return out
