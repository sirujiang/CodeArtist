"""Shared transport contract, not a common material model."""
import hashlib,math
class CapabilityError(ValueError):pass
def check(test,message):
    if not test:raise CapabilityError(message)
def seed_for(seed,id):return int.from_bytes(hashlib.sha256(f'{seed}:{id}'.encode()).digest()[:4],'little')
def finite(v):return isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v)
def points_ok(points,count):return isinstance(points,(tuple,list)) and len(points)>=count and all(isinstance(p,(tuple,list)) and len(p)==2 and all(finite(v) and 0<=v<=1 for v in p) for p in points)
def validate_operation(op,descriptor):
    kind=op.get('kind');check(kind in descriptor['operations'],f'{descriptor["id"]} does not support {kind}')
    check(isinstance(op.get('id'),str) and op['id'],'Every operation needs a stable ID')
    allowed={'appearance','id','kind','points','box','pigment','width','pressure','options','amount','rows','colors','at','scale','text','font_size','font_path','vertical','glyph_weight','glyph_core'}
    check(not set(op)-allowed,'Unknown operation fields: '+str(set(op)-allowed))
    if 'appearance' in op:
        from ..routing.appearance import SURFACES
        look=op['appearance']
        check(isinstance(look,dict) and look.get('surface') in SURFACES,'Invalid appearance surface')
        check(isinstance(look.get('emission'),bool),'Appearance emission must be bool')
        check(finite(look.get('highlight_strength')) and 0<=look['highlight_strength']<=1,'Invalid highlight strength')
    if 'glyph_weight' in op:
        check(kind=='fill' and finite(op['glyph_weight']) and 0<=op['glyph_weight']<=1,'glyph_weight requires fill geometry and a finite weight in [0,1]')
    if 'glyph_core' in op:
        check(kind=='fill' and finite(op['glyph_core']) and 0<=op['glyph_core']<=1,'glyph_core requires fill geometry and a finite weight in [0,1]')
    if kind in ('stroke','fill'):check(points_ok(op.get('points'),2 if kind=='stroke' else 3),'Invalid normalized path')
    if kind=='stroke':
        check(finite(op.get('width',20)) and op.get('width',20)>0,'width must be positive reference pixels')
        if 'pressure' in op:
            check(descriptor['pressure']!='unsupported','Pressure is not available in this implementation')
            check(isinstance(op['pressure'],list) and len(op['pressure'])>=2 and all(finite(v) and 0<=v<=2 for v in op['pressure']),'pressure must contain >=2 finite values in [0,2]')
    if kind=='ellipse':
        b=op.get('box');check(isinstance(b,list) and len(b)==4 and all(finite(v) and 0<=v<=1 for v in b) and b[0]<b[2] and b[1]<b[3],'Invalid normalized ellipse box')
    if kind=='dry':check(finite(op.get('amount',1)) and 0<=op.get('amount',1)<=1,'dry amount must be in [0,1]')
    opts=op.get('options',{});check(isinstance(opts,dict),'options must be an object')
    supported=descriptor['option_keys'].get(kind,[]);check(not set(opts)-set(supported),f'{descriptor["id"]}/{kind}: unsupported controls {set(opts)-set(supported)}')
    if 'surface' in opts and descriptor.get('surfaces'):check(opts['surface'] in descriptor['surfaces'],'Unsupported native surface preset')
    if kind=='sprite':
        rows=op.get('rows');check(isinstance(rows,list) and rows and all(isinstance(r,str) and len(r)==len(rows[0]) for r in rows) and len(rows[0])>0,'Sprite rows must form a rectangle')
        check(points_ok([op.get('at')],1),'Sprite at must be normalized')
        check(isinstance(op.get('scale',1),int) and op.get('scale',1)>0,'Sprite scale must be a positive native-grid integer')
        check(isinstance(op.get('colors'),dict),'Sprite colors required')
        check(all(k=='.' or k in op['colors'] for row in rows for k in row),'Sprite color key missing')
    if kind=='lettering':
        check(isinstance(op.get('text'),str) and bool(op['text']),'Lettering text required')
        check(points_ok([op.get('at')],1),'Lettering origin must be normalized')
        check(isinstance(op.get('font_path'),str),'Font path required')
        check(finite(op.get('font_size',30)) and op.get('font_size',30)>0,'Positive font size required')
