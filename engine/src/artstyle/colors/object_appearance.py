"""Authoring helpers for explicit, agent-selected object appearance plans."""
import copy
import json
from contextlib import contextmanager
from PIL import ImageColor
from ..api import ROOT
from ..scene.semantic_appearance import CATEGORIES


def use_object_appearance(painter, style=None):
    if painter.profile['backend']!='homely_oil':
        raise ValueError('Object appearance currently supports homely_oil')
    if style is None:
        style=json.loads((ROOT/painter.style/'semantic_style.json').read_text(encoding='utf-8'))
    painter._object_appearance_style=copy.deepcopy(style)
    if not hasattr(painter,'_object_appearance_plans'):painter._object_appearance_plans={}
    return painter


@contextmanager
def appearance_object(painter, object_id, category, object, *, policy=None, part='body', color_role='base'):
    if not hasattr(painter,'_object_appearance_style'):
        raise ValueError('Call use_object_appearance() before authoring appearance objects')
    if category not in CATEGORIES or not isinstance(object_id,str) or not object_id:
        raise ValueError('A known category and nonempty stable object ID are required')
    plans=painter._object_appearance_plans
    if policy is not None:
        if object_id in plans and plans[object_id]!=policy:
            raise ValueError('Conflicting policies for object '+object_id)
        plans[object_id]=copy.deepcopy(policy)
    elif object_id not in plans:
        raise ValueError('First scope for an object requires an explicit policy')
    old=getattr(painter,'_semantic',None)
    painter._semantic=dict(object_id=object_id,category=category,object=object,
                           part=part,color_role=color_role)
    try:yield painter
    finally:painter._semantic=old


def source_color(painter, color):
    # Native pigment names take precedence; hex colors retain authored values.
    palette=painter.profile['native_style']['palette']
    value=palette.get(color,color)
    return '#%02x%02x%02x'%ImageColor.getrgb(value)


def decorate_surface(painter, operation_id, decoration, quad):
    op=next((o for o in painter.ops if o['id']==operation_id),None)
    if op is None or op['kind']!='fill' or 'semantic' not in op:
        raise ValueError('Decoration needs a named semantic fill operation')
    if len(quad)!=4:raise ValueError('Surface quad requires four world-coordinate corners')
    op['semantic']['decoration']=decoration
    op['surfaces']=[dict(name='surface',quad=painter.xy(quad))]
