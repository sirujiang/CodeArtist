"""Reference color statistics and native pigment bindings, independent of geometry.

OpenCV is needed for offline fitting only. Rendering uses the saved JSON model.
"""
import copy
from pathlib import Path
import numpy as np
from PIL import Image,ImageColor

def fit_palette(reference, *, count=24, roi=(0,0,1,1), seed=41):
    import cv2
    source=Path(reference);im=Image.open(source).convert('RGB');w,h=im.size
    im=im.crop(tuple(round(v*(w if i%2==0 else h)) for i,v in enumerate(roi)))
    im.thumbnail((400,400));rgb=np.array(im);lab=cv2.cvtColor(rgb.astype(np.float32)/255,cv2.COLOR_RGB2LAB)
    cv2.setRNGSeed(seed)
    _,labels,centers=cv2.kmeans(lab.reshape(-1,3),count,None,(cv2.TERM_CRITERIA_EPS+cv2.TERM_CRITERIA_MAX_ITER,80,.04),3,cv2.KMEANS_PP_CENTERS)
    labels=labels.ravel();weights=np.bincount(labels,minlength=count)/len(labels)
    order=np.argsort(-weights);inverse=np.argsort(order);centers=centers[order];weights=weights[order]
    labels=inverse[labels].reshape(rgb.shape[:2]);adj=np.eye(count,dtype=float)
    for a,b in [(labels[:,:-1],labels[:,1:]),(labels[:-1,:],labels[1:,:])]:
        np.add.at(adj,(a.ravel(),b.ravel()),1);np.add.at(adj,(b.ravel(),a.ravel()),1)
    colors=np.rint(cv2.cvtColor(centers[None].astype(np.float32),cv2.COLOR_LAB2RGB)[0]*255).clip(0,255).astype(int)
    neighbors=[]
    for i in range(count):
        # Observed neighbors, bounded in Lab distance to retain local identity.
        dist=np.linalg.norm(centers-centers[i],axis=1);score=adj[i]*np.exp(-dist/22)
        ids=np.argsort(-score)[:5];vals=score[ids];vals/=vals.sum()
        neighbors.append({'indices':ids.tolist(),'weights':vals.tolist()})
    distance=np.linalg.norm(centers[:,None,:]-centers[None,:,:],axis=2)
    background=int(np.argmax(np.exp(-(distance/24)**2)@weights))
    return {'schema':'artstyle.color-model.v1','background_index':background,
            'rgb':colors.tolist(),'lab':centers.tolist(),
            'weights':weights.tolist(),'neighbors':neighbors,'lightness_quantiles':np.quantile(lab[:,:,0],[.05,.25,.5,.75,.95]).tolist(),
            'chroma_quantiles':np.quantile(np.linalg.norm(lab[:,:,1:],axis=2),[.05,.25,.5,.75,.95]).tolist(),
            }

def bind_profile(profile,model):
    """Return an isolated native profile; never mutate registered media implementation data."""
    if profile['backend']=='ink':
        raise ValueError('Ink uses native concentration allocation, not an RGB palette.')
    if model.get('schema')!='artstyle.color-model.v1':raise ValueError('Invalid color model schema')
    colors=np.asarray(model['rgb'],float);weights=np.asarray(model['weights'],float)
    if colors.ndim!=2 or colors.shape[1]!=3 or len(colors)!=len(weights) or not np.isfinite(colors).all() or np.any((colors<0)|(colors>255)):raise ValueError('Invalid fitted colors')
    if not np.isfinite(weights).all() or np.any(weights<0) or not np.isclose(weights.sum(),1):raise ValueError('Invalid fitted weights')
    p=copy.deepcopy(profile);s=p['native_style'];palette=s['palette'];old=copy.deepcopy(palette)
    if model.get('preserve_native'):
        if not isinstance(palette,dict):raise ValueError('Overlay palette requires named pigments')
        keys=['fit_'+str(i) for i in range(len(colors))]
        for key,c in zip(keys,model['rgb']):
            palette[key]=['#%02x%02x%02x'%tuple(c)] if p.get('pigment_format')=='hex_families' else c
        s['_color_model']=copy.deepcopy(model);p['_color_model']=copy.deepcopy(model)
        s['_fitted_keys']=keys
        # Family-aware media use their native family lookup for every new pigment.
        if 'families' in s:
            for i,key in enumerate(keys):s['families'][key]=[keys[j] for j in model['neighbors'][i]['indices']]
        return p
    def nearest(c):
        if isinstance(c,str):c=ImageColor.getrgb(c)
        elif profile.get('pigment_format')=='hex_families' and isinstance(c,list) and c and isinstance(c[0],str):c=np.mean([ImageColor.getrgb(v) for v in c],axis=0)
        return int(np.argmin(np.sum((colors-np.asarray(c))**2,axis=1)))
    if isinstance(palette,list):
        offset=len(palette);s['palette']=[colors[nearest(c)].astype(int).tolist() for c in palette]+model['rgb'];keys=list(range(offset,offset+len(colors)))
    else:
        for k,c in old.items():
            if p.get('pigment_format')=='hex_families' and isinstance(c,list) and c and isinstance(c[0],str):
                palette[k]=['#%02x%02x%02x'%tuple(colors[nearest(v)].astype(int)) for v in c]
            else:palette[k]=colors[nearest(c)].astype(int).tolist()
        keys=['fit_'+str(i) for i in range(len(colors))];palette.update(dict(zip(keys,model['rgb'])))
        # Different media consume the same statistical model through their own
        # original mechanisms: dots, absorption mixtures, ramps and ornament.
        for k in list(palette):
            i=nearest(palette[k]);n=model['neighbors'][i]
            if 'families' in s:s['families'][k]=[keys[i]]+[keys[j] for j in n['indices'] if j!=i][:3]
            if p['id']=='seurat':s.setdefault('mixtures',{})[k]={'colors':[keys[j] for j in n['indices']],'weights':n['weights']}
            if p['id'] in ('klee','matisse'):
                other=next((j for j in n['indices'] if j!=i),i);s.setdefault('pigment_families',{})[k]=keys[other]
        if p['id']=='matisse':
            # Large flat red families stay flat. Do not impose watercolor ramps.
            s['ramps']={k:[k,k] for k in palette}
    p['_color_model']=copy.deepcopy(model);s['_color_model']=copy.deepcopy(model);s['_fitted_keys']=keys
    p['aliases']['paper']=keys[model.get('background_index',0)] if p['id']!='klee' else 'paper'
    if p['id']=='klee':s['palette']['paper']=model['rgb'][int(np.argmax(np.array(model['lab'])[:,0]))]
    return p

def fitted_key(profile,index):
    return len(profile['native_style']['palette'])+index if isinstance(profile['native_style']['palette'],list) else 'fit_'+str(index)

def mark_colors(style,color):
    model=style.get('_color_model')
    if not model:return [color],[1]
    a=np.array(model['rgb']);i=int(np.argmin(np.sum((a-np.array(color))**2,axis=1)));n=model['neighbors'][i]
    return [model['rgb'][j] for j in n['indices']],n['weights']
