"""Late binding of authored object semantics to a style's colour and ornament.
No scene IDs or legacy pigment names are consulted by this module.
"""
import copy

CATEGORIES={'environment','furniture','household','character','vehicle','decoration','food',
            'architecture','textile','vessel','tool','plant','graphic','landscape'}

def resolve(tags,style):
 category=tags['category']
 if category not in CATEGORIES:raise ValueError('Unknown object category: '+category)
 obj=tags['object'];part=tags['part']
 if 'category_colors' in style:
  # Explicit surface roles are color-free; legacy pigment never selects a rule.
  roles=style['category_colors'][category]
  role=tags['color_role']
  overrides=style.get('object_colors',{}).get(obj,{})
  if role not in roles and role not in overrides:
   raise ValueError(f'Unknown color role {role} for {category}/{obj}')
  pigment=overrides.get(role,roles.get(role))
 else:
  pigment=style['colors'][tags['appearance']]
 key=tags.get('decoration')
 if not key:return {'pigment':pigment,'decoration':None}
 rule=style['decorations'][key]
 if obj not in rule['objects'] or category not in rule['categories'] or part not in rule['parts']:
  raise ValueError(f'Decoration {key} prohibited on {obj}/{part}/{category}')
 return {'pigment':pigment,'decoration':copy.deepcopy(rule)}

def compile_operations(operations,style):
 output=[]
 for original in operations:
  if 'semantic' not in original:
   output.append(copy.deepcopy(original));continue
  op=copy.deepcopy(original);tags=op.pop('semantic');surfaces=op.pop('surfaces',[])
  result=resolve(tags,style);op['pigment']=result['pigment'];output.append(op)
  rule=result['decoration']
  if rule:
   if not surfaces:raise ValueError('Decorated object requires authored surface coordinates')
   for surface in surfaces:
    shape=surface['quad'];options={k:rule[k] for k in ('motif','motif_scale','motif_jitter','motif_coverage','rows','cols')}
    options.update(pattern_surface=shape,motif_primary=style['colors'][rule['primary']],motif_secondary=style['colors'][rule['secondary']])
    # Stable surface IDs persist independently of frame time or operation order.
    output.append(dict(id=op['id']+'/decoration/'+surface['name'],kind='fill',pigment=result['pigment'],points=op['points'],options=options))
 return output


from contextlib import contextmanager

@contextmanager
def object_scope(p, category, object, material, part='body', appearance=None):
    if category not in CATEGORIES:
        raise ValueError('Unknown object category: '+category)
    if not all(isinstance(v,str) and v for v in (object,material,part)):
        raise ValueError('Object, material and part must be nonempty strings')
    old=getattr(p,'_semantic',None)
    p._semantic=dict(category=category,object=object,material=material,part=part,appearance=appearance)
    try:
        yield p
    finally:
        p._semantic=old

def compile_tagged(operations, rules):
    """Resolve explicit semantic rules; preserve legacy operations without tags.

    Metadata lives in the authored operations; the native contract receives only
    render fields. Unknown explicit appearances fail instead of guessing a hue.
    """
    output=[]
    for original in operations:
        op=copy.deepcopy(original)
        tags=op.pop('semantic',None)
        key=tags.get('appearance') if tags else None
        if tags and not key:
            matches=[name for name,rule in rules.items() if
                all(field in rule for field in ('object','material')) and
                all(tags.get(field) in rule[field] for field in ('category','object','material','part') if field in rule)]
            if len(matches)>1: raise ValueError('Ambiguous semantic appearance: '+str(matches))
            if matches:key=matches[0]
        if key:
            if key not in rules: raise ValueError('Unknown semantic appearance: '+key)
            rule=rules[key]
            for field in ('category','object','material','part'):
                if field in rule and tags[field] not in rule[field]:
                    raise ValueError(f'{key} prohibited for {field}={tags[field]}')
            op['pigment']=rule['pigment']
            op['options'].update(copy.deepcopy(rule.get('options',{})))
        output.append(op)
    return output
