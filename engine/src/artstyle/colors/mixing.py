"""Continuous semantic color transfer, retaining authored color differences."""
import copy
import numpy as np
from PIL import ImageColor
from ..scene.semantic_appearance import compile_operations, resolve


def to_oklab(rgb):
    c=np.asarray(rgb,dtype=float)/255
    c=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
    lms=c @ np.array([[.4122214708,.5363325363,.0514459929],
                      [.2119034982,.6806995451,.1073969566],
                      [.0883024619,.2817188376,.6299787005]]).T
    return np.cbrt(lms) @ np.array([[.2104542553,.793617785,-.0040720468],
                                  [1.9779984951,-2.428592205,.4505937099],
                                  [.0259040371,.7827717662,-.808675766]]).T


def from_oklab(lab):
    L,a,b=np.asarray(lab,dtype=float)
    l,m,s=(np.array([L+.3963377774*a+.2158037573*b,
                    L-.1055613458*a-.0638541728*b,
                    L-.0894841775*a-1.291485548*b]))**3
    c=np.array([4.0767416621*l-3.3077115913*m+.2309699292*s,
                -1.2684380046*l+2.6097574011*m-.3413193965*s,
                -.0041960863*l-.7034186147*m+1.707614701*s])
    c=np.clip(c,0,1)
    return np.rint(255*np.where(c<=.0031308,12.92*c,1.055*c**(1/2.4)-.055)).astype(int).tolist()


def blend_color(source, target, strength=.35, lightness_strength=.15):
    if not 0<=strength<=1 or not 0<=lightness_strength<=1:
        raise ValueError('Color blend strengths must be in [0,1]')
    a,b=to_oklab(source),to_oklab(target)
    return from_oklab(a+(b-a)*np.array([lightness_strength,strength,strength]))


def compile_document(document, style, palette):
    """Compile tags and optionally attach a local palette without editing geometry.

    source_color is explicit authored metadata, never inferred from object names.
    Category candidates constrain targets; source colors remain continuous.
    """
    result=copy.deepcopy(document)
    result.pop('semantic_style',None)
    result['operations']=compile_operations(document['operations'],style)
    config=style.get('color_blend')
    if not config:return result
    native={k:ImageColor.getrgb(v) for k,v in palette.items()}
    swatches=[];neighbors=[];audit=[]
    by_id={op['id']:op for op in result['operations']}
    for original in document['operations']:
        if 'semantic' not in original:continue
        tags=original['semantic'];source=ImageColor.getrgb(tags['source_color'])
        object_id=tags.get('object_id')
        plans=document.get('object_appearance',{})
        if object_id is not None and object_id not in plans:
            raise ValueError('Missing appearance plan for object: '+object_id)
        plan=plans.get(object_id,{})
        policy=dict(plan)
        policy.update(plan.get('roles',{}).get(tags['color_role'],{}))
        preferred=resolve(tags,style)['pigment']
        candidates=policy.get('candidates',config['candidates'][tags['category']])
        if not candidates or any(k not in native for k in candidates):
            raise ValueError('Object color candidates must name native pigments')
        if tags['color_role'] in ('detail','eye') and 'candidates' not in policy:
            candidates=[preferred]
        lab=to_oklab(source)
        target=min(candidates,key=lambda k:float(np.sum((to_oklab(native[k])-lab)**2)))
        amount=policy.get('strength',tags.get('style_strength',config.get('strength',.35)))
        light=policy.get('lightness_strength',config.get('lightness_strength',.15))
        target_rgb=blend_color(native[target],native[preferred],
                               policy.get('semantic_bias',config.get('semantic_bias',.25)),
                               policy.get('target_lightness_bias',.15))
        rgb=blend_color(source,target_rgb,amount,light)
        index=len(swatches)
        # Local tonal neighbors retain painted variation without mixing unrelated hues.
        center=to_oklab(rgb)
        family=[rgb,from_oklab(center+[-.018,0,0]),from_oklab(center+[.018,0,0])]
        swatches.extend(family)
        neighbors.extend([{'indices':[index,index+1,index+2],'weights':[.6,.2,.2]} for _ in family])
        by_id[original['id']]['pigment']='fit_'+str(index)
        audit.append(dict(id=original['id'],object_id=object_id,source=tags['source_color'],
                          target=target,rgb=rgb,strength=amount,lightness_strength=light,
                          reason=plan.get('reason','style default')))
    n=len(swatches)
    if not n:return result
    result['color_model']=dict(schema='artstyle.color-model.v1',rgb=swatches,
        weights=[1/n]*n,neighbors=neighbors,background_index=0,
        scope='Semantic weighted object colors; local to this document')
    result['semantic_color_audit']=audit
    return result
