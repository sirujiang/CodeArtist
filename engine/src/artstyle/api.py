import copy,json
from dataclasses import dataclass
from pathlib import Path
from .core.contracts import CapabilityError, check, validate_operation
from .rendering.backends import BACKENDS
ROOT=Path(__file__).parent/'profiles'
_registered={}
def list_styles():return sorted(set(p.parent.name for p in ROOT.glob('*/profile.json'))|set(_registered))
def describe(style):
    check(style in list_styles(),'Unknown style: '+str(style))
    if style in _registered:return copy.deepcopy(_registered[style][0])
    profile=json.loads((ROOT/style/'profile.json').read_text(encoding='utf-8'))
    local=ROOT/style
    if (local/'reference_color_model.json').exists():profile['reference_color_model']=str(local/'reference_color_model.json')
    return profile
def register_style(descriptor,factory):
    check(isinstance(descriptor.get('id'),str) and descriptor['id'] not in list_styles(),'Style ID must be new')
    for key in ('operations','option_keys','pressure','quality_status','native_style'):check(key in descriptor,'Descriptor missing '+key)
    check(callable(factory),'Implementation factory must be callable');_registered[descriptor['id']]=(copy.deepcopy(descriptor),factory)
@dataclass
class RenderResult:
    image:object
    trace:list
    state:dict
    descriptor:dict
    def save(self,path):
        path=Path(path);path.parent.mkdir(parents=True,exist_ok=True);self.image.save(path)
        metadata = {'style': self.descriptor['id'],
                    'native_version': self.descriptor['native_style']['version'],
                    'trace': self.trace, 'state': self.state,
                    'quality_status': self.descriptor['quality_status']}
        if 'color_plan' in self.descriptor:
            metadata['color_plan'] = self.descriptor['color_plan']
        path.with_suffix('.trace.json').write_text(
            json.dumps(metadata, ensure_ascii=False, indent=2), encoding='utf-8')
class StyleSurface:
    def __init__(self,style,size=(1440,1080),seed=41,color_model=None):
        self.descriptor=describe(style);check(len(size)==2 and all(isinstance(v,int) and v>=64 for v in size),'Canvas size must be >=64 integer pixels')
        if color_model is not None:
            from .colors.fitting import bind_profile
            self.descriptor=bind_profile(self.descriptor,color_model)
        factory=_registered[style][1] if style in _registered else BACKENDS[self.descriptor['backend']]
        self.backend=factory(self.descriptor,tuple(size),seed)
        for method in ('apply','snapshot','inspect_state'):check(callable(getattr(self.backend,method,None)),'Implementation missing '+method)
        self.trace=[];self.ids=set()
    def apply(self,operation):
        op=copy.deepcopy(operation);validate_operation(op,self.descriptor);check(op['id'] not in self.ids,'Duplicate operation ID')
        # Native painter owns the shared surface and all blending. No flattening of separate tiles.
        if 'glyph_weight' in op and hasattr(self.backend, 'apply_glyph'):
            self.backend.apply_glyph(op)
        elif 'glyph_weight' in op:
            from .scene.typography import apply_weighted_glyph
            apply_weighted_glyph(self.backend,op)
        else:self.backend.apply(op)
        self.ids.add(op['id']);self.trace.append(op);return self
    def snapshot(self):return RenderResult(self.backend.snapshot(),copy.deepcopy(self.trace),self.backend.inspect_state(),copy.deepcopy(self.descriptor))
def open_surface(style,*,size=(1440,1080),seed=41,color_model=None):return StyleSurface(style,size,seed,color_model)
def render_document(document,style,*,size=None,seed=41,color_model=None,painterly=None):
    """Render an authored or compiled scene. Leave painterly unset for production.

    False explicitly requests the underlying medium for diagnostic comparisons.
    """
    if isinstance(document,(str,Path)):document=json.loads(Path(document).read_text(encoding='utf-8'))
    if document.get('schema')=='artstyle.authored.v1':
        check(color_model is None,'Authored color planning cannot be combined with a replacement color_model')
        from .colors.pipeline import compile_colors
        document,_=compile_colors(document,style)
    if document.get('semantic_style') is not None:
        check(not document.get('color_intent') and color_model is None and not document.get('color_model'),
              'Semantic appearance owns color allocation; do not combine color allocators')
        check(not document.get('form_intent'),'Compile form intent before assigning semantic objects')
        check(describe(style)['backend']=='homely_oil','Object appearance currently supports homely_oil')
        from .colors.mixing import compile_document
        document=compile_document(document,document['semantic_style'],describe(style)['native_style']['palette'])
    form_report=None
    if document.get('form_intent'):
        from .scene.draft_forms import interpret_draft
        document,form_report=interpret_draft(document,style,seed=seed)
    allocation=None
    if document.get('color_intent'):
        from .colors.palette import allocate_style_palette
        intent=document['color_intent']
        document,allocation=allocate_style_palette(document,style,intent['groups'],contrasts=intent.get('contrasts'),model=color_model or document.get('color_model'),color_policy=intent.get('color_policy'))
    check(document.get('schema')=='artstyle.document.v1','Expected artstyle.document.v1')
    check(isinstance(document.get('operations'),list),'operations required')
    profile=describe(style);ids=set()
    for op in document['operations']:
        validate_operation(op,profile);check(op['id'] not in ids,'Duplicate operation ID');ids.add(op['id'])
    supported = ('cezanne','gordonhunt','kurtis','garybunt','riona','saitou','catherinecordasco','garo','kitagishi','lashley')
    gallery = profile["backend"] == "gallery"
    if gallery:
        # Gallery media paint in their native snapshot, without a second study pass.
        native_paint = painterly is not False
        painterly = False
    if painterly is None:
        painterly = (style in supported and style not in _registered and
                     'color_plan' in document and all('appearance' in op for op in document['operations']))
    if painterly:
        check(style in supported, 'No painterly medium for '+style)
        check(all('appearance' in op for op in document['operations']), 'Painterly mode requires a semantic scene')
    surface=open_surface(style,size=tuple(size or document.get('size',[1440,1080])),seed=seed,color_model=color_model or document.get('color_model'))
    if gallery:
        surface.backend.painterly = native_paint
    if painterly and style == 'garo':
        surface.backend.native.fine_ink = True
    if painterly and style in ('lashley','kitagishi'):
        surface.backend.painterly = True
    for op in document['operations']:surface.apply(op)
    result=surface.snapshot()
    if painterly:
        from .media.study import paint
        passes = []
        plate = surface.backend.native.image if style == 'garo' else None
        result.image = paint(result.image, document['operations'], style, seed, report=passes, plate=plate)
        result.state['paint_passes'] = passes
        result.state['painterly'] = True
    if 'color_plan' in document:result.descriptor['color_plan']=copy.deepcopy(document['color_plan'])
    if allocation is not None:result.descriptor['color_allocation']=allocation
    if form_report is not None:result.descriptor['form_interpretation']=form_report
    if 'semantic_color_audit' in document:
        result.descriptor['semantic_color_audit']=copy.deepcopy(document['semantic_color_audit'])
    return result
