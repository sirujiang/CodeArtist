"""Frame-level contrast allocation and style-owned tonal families."""
import numpy as np
from ..core.cv import rgb_to_lab
from ..routing.appearance import surface
from .pipeline import representative


def bounds(op):
    if 'box' in op:
        return op['box']
    points = np.asarray(op.get('points', []))
    if len(points) < 3:
        return None
    low, high = points.min(axis=0), points.max(axis=0)
    return [*low, *high]


def allocate(document, values, fixed, locked, profile, policy):
    cfg = policy.get('composition')
    if not cfg:
        return []
    palette = {k: representative(v) for k,v in profile['native_style']['palette'].items()}
    names = list(palette)
    labs = rgb_to_lab(np.asarray(list(palette.values()),np.float32)[None]/255)[0]
    lightness = dict(zip(names, labs[:,0]))
    backgrounds = []
    changes = []
    for op in document['operations']:
        tags = op.get('semantic', {})
        item = values[op['id']]
        role = tags.get('color_role','base')
        box = bounds(op)
        is_background = tags.get('depth') == 'background' or role == 'background' or surface(tags) in ('sky','water','ground')
        if box and role in ('base','subject','background','paint'):
            area = max(0,box[2]-box[0])*max(0,box[3]-box[1])
            # Use only large underlying surfaces, never recolour from scene IDs.
            underneath = [b for b in backgrounds if min(box[2],b[0][2])>max(box[0],b[0][0])
                          and min(box[3],b[0][3])>max(box[1],b[0][1])
                          and b[2] != tags.get('object_id')]
            old_lock = locked.get(op['id'], {})
            frozen = old_lock.get('signature') == item['signature']
            if underneath and not is_background and not frozen:
                background = underneath[-1][1]
                old = item['native_pigment']
                if abs(lightness[old]-lightness[background]) < cfg['minimum_lightness_gap']:
                    candidates = policy.get('objects',{}).get(tags.get('object'),policy['groups'][surface(tags)])
                    eligible = [k for k in candidates if abs(lightness[k]-lightness[background]) >= cfg['minimum_lightness_gap']]
                    if eligible:
                        old_lab = labs[names.index(old)]
                        chosen = min(eligible,key=lambda k:float(np.linalg.norm(labs[names.index(k)]-old_lab)))
                        item.update(native_pigment=chosen,rgb=palette[chosen],reason=item['reason']+'/background_contrast')
                        changes.append(dict(id=op['id'],previous=old,selected=chosen,background=background))
            if is_background and area >= .06:
                backgrounds.append((box,item['native_pigment'],tags.get('object_id')))
        key = item['native_pigment']
        # Use the material's base pigment plus native cool shadow and pale light.
        # Warm cores are reserved for luminous subjects.
        emission = surface(tags) == 'light'
        shadow = palette[cfg['shadow']]
        light = palette[cfg['warm_light'] if emission else cfg['cool_light']]
        base = np.asarray(palette[key],float)
        tones = [np.rint(base*.55+np.asarray(shadow)*.45).astype(int).tolist(),
                 palette[key], np.rint(base*.55+np.asarray(light)*.45).astype(int).tolist()]
        if role in ('text','eye','contour','shadow'):
            tones = [palette[key]]*3
        item['tones'] = tones
        fixed[op['id']] = dict(item)
    return changes
