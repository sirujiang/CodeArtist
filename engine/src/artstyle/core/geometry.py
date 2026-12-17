"""Geometric contact footprint. No paper, color, masking or painting happens here."""
import math
import numpy as np
def resample(points,size,spacing=2):
    p=np.asarray(points,dtype=float)*np.asarray(size);dist=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    if dist[-1]<1e-8:raise ValueError('Stroke path must have nonzero length')
    t=np.linspace(0,dist[-1],max(2,int(dist[-1]/spacing)+1));out=np.column_stack([np.interp(t,dist,p[:,j]) for j in range(2)])
    return out,t/dist[-1]
def footprint(points,size,width_px,pressure):
    p,t=resample(points,size);tangent=np.gradient(p,axis=0);norm=np.maximum(np.linalg.norm(tangent,axis=1),1e-6);normal=np.column_stack([-tangent[:,1],tangent[:,0]])/norm[:,None]
    widths=np.interp(t,np.linspace(0,1,len(pressure)),pressure)*width_px*.5
    left=p+normal*widths[:,None];right=p-normal*widths[:,None]
    return [(float(x/size[0]),float(y/size[1])) for x,y in np.concatenate([left,right[::-1]])]
def ellipse_points(box,count=80):
    x0,y0,x1,y1=box;return [((x0+x1)/2+(x1-x0)/2*math.cos(j*math.tau/count),(y0+y1)/2+(y1-y0)/2*math.sin(j*math.tau/count)) for j in range(count)]
