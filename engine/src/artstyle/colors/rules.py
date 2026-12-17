"""Shared colour-selection policy. Profiles own all weights and restrictions."""
import math
import numpy as np


PARAMETERS = {'mode', 'semantic_penalty', 'lightness_weight', 'chroma_weight',
              'hue_weight', 'native_name_first'}


def validate_selection(selection, surfaces):
    """Reject invalid profiles on load rather than silently changing colours."""
    if not PARAMETERS <= selection.keys():
        raise ValueError('Incomplete colour selection policy')
    def check(values):
        if set(values) - PARAMETERS:
            raise ValueError('Unknown colour selection parameter')
        if values.get('mode', 'semantic_group') not in ('semantic_group', 'full_palette', 'adaptive_palette'):
            raise ValueError('Unknown candidate mode')
        for key in PARAMETERS - {'mode', 'native_name_first'}:
            if key in values and (isinstance(values[key], bool) or not isinstance(values[key], (int,float))
                                  or not math.isfinite(values[key]) or values[key] < 0):
                raise ValueError('Invalid colour selection weight: ' + key)
        if 'native_name_first' in values and not isinstance(values['native_name_first'], bool):
            raise ValueError('native_name_first must be boolean')
    check({k: selection[k] for k in PARAMETERS})
    if set(selection) - PARAMETERS - {'surfaces','roles','tonal_limits'}:
        raise ValueError('Unknown colour selection policy field')
    if set(selection.get('surfaces',{})) - surfaces:
        raise ValueError('Unknown selection surface')
    for scope in ('surfaces','roles'):
        for values in selection.get(scope,{}).values():
            check(values)
    for limits in selection.get('tonal_limits',{}).values():
        if set(limits) - {'min_quantile','max_quantile'}:
            raise ValueError('Unknown tonal limit')
        if any(isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v)
               or not 0 <= v <= 1 for v in limits.values()):
            raise ValueError('Tonal quantiles must be in [0,1]')
        if limits.get('min_quantile',0) > limits.get('max_quantile',1):
            raise ValueError('Reversed tonal limits')


def selection_rules(policy, group, role, light_kind=None):
    selection=policy['selection']
    # A semantic light may be geometrically inside sky or another surface.
    from ..routing.appearance import light_colors
    effective_group='light' if light_colors(policy, light_kind) else group
    result={k:selection[k] for k in PARAMETERS}
    result.update(selection.get('surfaces',{}).get(effective_group,{}))
    result.update(selection.get('roles',{}).get(role,{}))
    return result, selection.get('tonal_limits',{}).get(role,{})


def colour_distances(labs, target, rules):
    delta=labs-target
    light=(delta[:,0]*rules['lightness_weight'])**2
    cw,hw=rules['chroma_weight'],rules['hue_weight']
    if cw == hw:
        # Equal hue/chroma weights are exactly the former weighted Lab metric.
        chromatic=np.sum((delta[:,1:]*cw)**2,axis=1)
    else:
        dc=np.linalg.norm(labs[:,1:],axis=1)-np.linalg.norm(target[1:])
        dh2=np.maximum(0,np.sum(delta[:,1:]**2,axis=1)-dc**2)
        chromatic=(dc*cw)**2+dh2*hw**2
    return np.sqrt(light+chromatic)
