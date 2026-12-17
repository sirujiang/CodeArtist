"""Style-owned palette allocation with optional explicit group colour policies.

Callers supply only grouping, visual roles and contrast relationships. Geometry
estimates visible areas; the reference defines candidate colours and their budget.
"""
import copy,json,hashlib
from pathlib import Path
from functools import lru_cache
import numpy as np
from PIL import Image,ImageDraw
from ..api import describe
from .fitting import fitted_key

@lru_cache(maxsize=64)
def style_color_model(style):
    p=describe(style)
    if p.get('reference_color_model'):
        model=json.loads(Path(p['reference_color_model']).read_text(encoding='utf-8'))
        # Early migrated profiles stored the sampled RGB histogram but not the
        # derived Lab/neighbour fields used by the shared allocator.  Complete
        # those deterministic derived fields at load time so the profile can
        # participate in generic scene transfer without bundling its source art.
        if 'lab' not in model:
            from ..core.cv import rgb_to_lab
            rgb=np.asarray(model['rgb'],np.float32)
            lab=rgb_to_lab((rgb/255)[None])[0]
            distance=np.linalg.norm(lab[:,None]-lab[None,:],axis=2)
            neighbors=[]
            for row in distance:
                ids=np.argsort(row)[:5]
                weights=np.exp(-((row[ids]/19)**2));weights/=weights.sum()
                neighbors.append({'indices':ids.astype(int).tolist(),'weights':weights.tolist()})
            model.update(schema='artstyle.color-model.v1',lab=lab.tolist(),neighbors=neighbors,
                         background_index=int(np.argmax(model['weights'])),
                         scope='Derived from packaged RGB reference statistics; source-free runtime model.')
        return model
    raise FileNotFoundError("Packaged style statistics required: "+style)

def palette_id(model):
    """Only aggregate colour values identify a cached plan."""
    fields = ("rgb", "lab", "weights", "neighbors", "background_index",
              "lightness_quantiles", "chroma_quantiles", "background_policy")
    data = {key: model[key] for key in fields if key in model}
    return hashlib.sha256(json.dumps(data,sort_keys=True).encode()).hexdigest()

def allocate_style_palette(document,style,groups,*,contrasts=None,model=None,color_policy=None,palette_plan=None):
    """groups maps operation id to {group, role}.

    Optional color_policy maps group IDs to {rgb, weight, match_reference}.
    Without it, input pigment names do not determine output hues.

    Roles: background, paint, text, contour, highlight. Contrasts maps a group
    to another group against which it needs to remain distinguishable.
    """
    if palette_plan is not None:
        if palette_plan['style'] != style:
            raise ValueError('Palette plan style mismatch')
        doc=copy.deepcopy(document)
        model=copy.deepcopy(palette_plan['model'])
        report=copy.deepcopy(palette_plan['report'])
        assigned=report['assigned_groups']
        missing={groups[o['id']]['group'] for o in doc['operations']} - set(assigned)
        # Newly visible groups must not trigger a global reallocation or depend
        # on which frame a parallel worker happened to render first.
        import hashlib
        for group in sorted(missing):
            role=next(v.get('role','paint') for v in groups.values() if v['group']==group)
            candidates=np.flatnonzero(np.asarray(model['weights'])>0)
            light=np.asarray(model['lab'])[:,0]
            if role in ('contour','text'): candidates=candidates[np.argsort(light[candidates])[:5]]
            elif role=='highlight': candidates=candidates[np.argsort(light[candidates])[-7:]]
            spec=(color_policy or {}).get(group)
            if spec and spec.get('match_reference'):
                target=np.asarray(spec['rgb'])
                idx=int(candidates[np.argmin(np.linalg.norm(np.asarray(model['rgb'])[candidates]-target,axis=1))])
            else:
                idx=int(candidates[int.from_bytes(hashlib.sha256(group.encode()).digest()[:8],'big')%len(candidates)])
            assigned[group]=dict(cluster=idx,rgb=model['rgb'][idx],role=role,visible_area=0.)
        profile=describe(style)
        for op in doc['operations']:
            idx=assigned[groups[op['id']]['group']]['cluster']
            if profile['backend']=='ink':
                op['pigment']='ink'
                op['options'].update(ink=max(.015,(1-model['lab'][idx][0]/100)*1.8))
            else:
                op['pigment']=fitted_key(profile,idx)
                if 'ramp' in op['options']:
                    op['options']['ramp']=[fitted_key(profile,k) for k in model['neighbors'][idx]['indices'][:3]]
        if profile['backend']!='ink':doc['color_model']=model
        report['temporally_locked']=True
        return doc,report
    doc=copy.deepcopy(document);model=copy.deepcopy(model or style_color_model(style))
    profile=describe(style);ops=doc['operations'];contrasts=contrasts or {}
    names=list(dict.fromkeys(groups[o['id']]['group'] for o in ops));ix={n:i+1 for i,n in enumerate(names)}
    roles={v['group']:v.get('role','paint') for v in groups.values()}
    owner=Image.new('I',(480,270),0);d=ImageDraw.Draw(owner)
    for op in ops:
        value=ix[groups[op['id']]['group']]
        if op['kind']=='fill':d.polygon([(x*480,y*270) for x,y in op['points']],fill=value)
        elif op['kind']=='ellipse':d.ellipse([v*(480 if k%2==0 else 270) for k,v in enumerate(op['box'])],fill=value)
        elif op['kind']=='stroke':d.line([(x*480,y*270) for x,y in op['points']],fill=value,width=max(1,round(op.get('width',2)*.48)))
    a=np.asarray(owner);area=np.bincount(a.ravel(),minlength=len(names)+1)/a.size
    lab=np.array(model['lab']);weights=np.array(model['weights']);L=lab[:,0]
    dist=np.linalg.norm(lab[:,None]-lab[None,:],axis=2);kernel=np.exp(-(dist/19)**2);kernel/=kernel.sum(axis=1,keepdims=True)
    wanted=weights@kernel;actual=np.zeros(len(weights));bg=int(model['background_index']);assigned={}
    # A style's dominant colour owns the ground, rather than generic cream.
    for n in names:
        if roles[n]=='background':assigned[n]=bg;actual+=area[ix[n]]*kernel[bg]
    order=sorted([n for n in names if n not in assigned],key=lambda n:-area[ix[n]])
    for n in order:
        role=roles[n];parent=contrasts.get(n);against=assigned.get(parent,bg)
        candidates=np.arange(len(weights))
        if role=='text':candidates=np.array([int(np.argmax(np.abs(L-L[against])))])
        elif role=='contour':candidates=np.argsort(L)[:5]
        elif role=='highlight':candidates=np.argsort(L)[-7:]
        else:
            # Structural foreground separation; no "fruit=yellow" preference.
            threshold=min(22,float(dist[against].max())*.55)
            candidates=candidates[dist[against]>=threshold]
            if not len(candidates):candidates=np.arange(len(weights))
        mass=max(area[ix[n]],.001)
        scores=[np.sum((wanted-actual-mass*kernel[k])**2)-mass*.015*weights[k] for k in candidates]
        chosen=int(candidates[np.argmin(scores)]);assigned[n]=chosen;actual+=area[ix[n]]*kernel[chosen]
    # Text is resolved again after its underlying label has been allocated.
    for n,parent in contrasts.items():
        if n in assigned and parent in assigned and roles[n]=='text':assigned[n]=int(np.argmax(np.abs(L-L[assigned[parent]])))
    weighted_report={}
    if color_policy:
        if profile['backend']=='ink':raise ValueError('RGB colour policies require a colour-capable backend.')
        model,assigned,weighted_report=_blend_group_colors(model,assigned,color_policy)
    for op in ops:
        group=groups[op['id']]['group'];idx=assigned[group]
        if profile['backend']=='ink':
            op['pigment']='ink';op['options'].update(ink=max(.015,(1-L[idx]/100)*1.8))
        else:
            op['pigment']=fitted_key(profile,idx)
            # Explicit ramps previously embedded by scene/material code cannot
            # reintroduce fixed hues; use adjacent observed pigments instead.
            if 'ramp' in op['options']:
                near=model['neighbors'][idx]['indices'][:3]
                op['options']['ramp']=[fitted_key(profile,k) for k in near]
    if profile['backend']!='ink':doc['color_model']=model
    report=dict(style=style,palette_id=palette_id(model),background_cluster=bg,
        assigned_groups={n:dict(cluster=k,rgb=model['rgb'][k],role=roles[n],visible_area=float(area[ix[n]])) for n,k in assigned.items()},
        estimated_area_error=float(np.linalg.norm(wanted-actual)),input_pigments_ignored=True,color_policy=weighted_report,
        note='Native spread and mixing change final area statistics. This is a reference palette allocation, not exact artwork reproduction.')
    return doc,report


def _blend_group_colors(model,assigned,policy):
    """Blend explicit intrinsic/ambient colours into native pigment families in Lab.

    Policy keys are group IDs. Values: rgb (0..255), weight (0..1), and
    match_reference (optional). Matching uses the nearest reference pigment;
    ambient tints preserve the existing style allocation. Original model entries
    remain intact; new local families prevent native mixing from undoing identity.
    No rendered pixels are recoloured.
    """
    from ..core.cv import rgb_to_lab, lab_to_rgb
    result=copy.deepcopy(model);out=dict(assigned);report={}
    original_lab=np.asarray(model['lab'],np.float32)
    for group,spec in policy.items():
        if group not in assigned:continue
        weight=float(spec['weight']);rgb=np.asarray(spec['rgb'],np.float32)
        if not 0<=weight<=1 or rgb.shape!=(3,) or not np.isfinite(rgb).all() or np.any(rgb<0) or np.any(rgb>255):
            raise ValueError('Invalid colour policy for '+group)
        if weight==0:continue
        target=rgb_to_lab((rgb/255).reshape(1,1,3))[0,0]
        root=int(np.argmin(np.linalg.norm(original_lab-target,axis=1))) if spec.get('match_reference',False) else assigned[group]
        ids=list(dict.fromkeys([root]+model['neighbors'][root]['indices']))
        newids=list(range(len(result['rgb']),len(result['rgb'])+len(ids)))
        for old in ids:
            blended=(1-weight)*original_lab[old]+weight*target
            value=np.rint(lab_to_rgb(blended.reshape(1,1,3).astype(np.float32))[0,0]*255).clip(0,255).astype(int).tolist()
            result['rgb'].append(value);result['lab'].append(blended.tolist());result['weights'].append(0.)
            result['neighbors'].append({'indices':newids,'weights':[1/len(ids)]*len(ids)})
        out[group]=newids[0]
        report[group]={'intrinsic_rgb':rgb.astype(int).tolist(),'intrinsic_weight':weight,'style_weight':1-weight,'reference_cluster':root,'rgb':result['rgb'][newids[0]]}
    result['scope']=model.get('scope','')+' Explicit group colour policies blended before native rendering.'
    return result,out,report
