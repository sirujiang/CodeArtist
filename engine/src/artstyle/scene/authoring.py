"""Style-independent layout helpers. All visible marks still use native media."""
import copy
import math
from contextlib import contextmanager
from functools import lru_cache

from PIL import ImageFont
from .glyphs import glyph_contours


STYLE_DEFAULT_FONTS = {
    'kitagishi': [
        '/System/Library/Fonts/Noteworthy.ttc',
        '/System/Library/Fonts/Supplemental/ChalkboardSE.ttc',
        '/System/Library/Fonts/Supplemental/Bradley Hand Bold.ttf',
    ],
    'saitou': [
        '/System/Library/Fonts/Supplemental/Chalkduster.ttf',
        '/System/Library/Fonts/Noteworthy.ttc',
        '/System/Library/Fonts/Supplemental/ChalkboardSE.ttc',
    ],
    'lashley': [
        '/System/Library/Fonts/Supplemental/Georgia Bold.ttf',
        '/System/Library/Fonts/Supplemental/Baskerville.ttc',
        '/System/Library/Fonts/Palatino.ttc',
    ],
    'riona': [
        '/System/Library/Fonts/Supplemental/Georgia Bold.ttf',
        '/System/Library/Fonts/MarkerFelt.ttc',
        '/System/Library/Fonts/Palatino.ttc',
    ],
    'kurtis': [
        '/System/Library/Fonts/Supplemental/Georgia Bold.ttf',
        '/System/Library/Fonts/Palatino.ttc',
    ],
}

HAND_WOBBLE_STYLES = {'kitagishi', 'saitou'}


@lru_cache(maxsize=64)
def resolve_font(font=None, style=None):
    """Return an actual installed font, preferring authentic hand-lettered/painted fonts per style."""
    candidates = []
    if font:
        candidates.append(font)
        low = str(font).lower()
        is_serif = 'serif' in low or 'times' in low or 'georgia' in low
        is_bold = 'bold' in low or 'bd' in low
        is_hand = 'hand' in low or 'chalk' in low or 'brush' in low or 'marker' in low
        if is_hand:
            candidates.extend(STYLE_DEFAULT_FONTS['kitagishi'])
        elif is_serif and is_bold:
            candidates.extend(['Georgia Bold.ttf', 'Times New Roman Bold.ttf', '/System/Library/Fonts/Supplemental/Georgia Bold.ttf', '/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf', 'DejaVuSerif-Bold.ttf'])
        elif is_serif:
            candidates.extend(['Georgia.ttf', 'Times New Roman.ttf', '/System/Library/Fonts/Supplemental/Georgia.ttf', '/System/Library/Fonts/Supplemental/Times New Roman.ttf', 'DejaVuSerif.ttf'])
        elif is_bold:
            candidates.extend(['Arial Bold.ttf', '/System/Library/Fonts/Supplemental/Arial Bold.ttf', 'DejaVuSans-Bold.ttf'])
    elif style in STYLE_DEFAULT_FONTS:
        candidates.extend(STYLE_DEFAULT_FONTS[style])
    candidates.extend(['DejaVuSans.ttf', 'arial.ttf', 'Arial.ttf', '/System/Library/Fonts/Supplemental/Arial.ttf', '/System/Library/Fonts/Helvetica.ttc'])
    for candidate in candidates:
        try:
            face = ImageFont.truetype(candidate, 110)
            return str(face.path)
        except OSError:
            pass
    raise FileNotFoundError(f'No usable font: {candidates}; supply an installed font path')


@lru_cache(maxsize=512)
def text_metrics(text, font=None, style=None):
    path = resolve_font(font, style)
    face = ImageFont.truetype(path, 110)
    x0, y0, x1, y1 = face.getbbox(text)
    # glyph_contours reserves three pixels around each side.
    return path, max(1, x1-x0+6), max(1, y1-y0+6)


def text_box(p, text, bounds, color='dark', *, id, font=None, align='left', valign='center',readable=True,style_weight=None,screen_space=None):
    """Fit without stretching, keep stable IDs, and paint glyphs with the native style.

    Bounds are [x,y,width,height] in Painter coordinates. Small labels receive a
    clean pigment core while their silhouette stays native. Returns layout
    metadata; it does not claim visual correctness.
    """
    x, y, w, h = bounds
    if w <= 0 or h <= 0 or not all(math.isfinite(v) for v in bounds):
        raise ValueError('Text bounds must have positive finite width/height')
    if align not in ('left', 'center', 'right') or valign not in ('top', 'center', 'bottom'):
        raise ValueError('Invalid text alignment')
    style_id = getattr(p, 'style', None)
    path, fw, fh = text_metrics(text, font, style_id)
    sx, sy = p.size[0]/1000, p.size[1]/562.5
    scale = min(w*sx/fw, h*sy/fh)
    tw, th = fw*scale/sx, fh*scale/sy
    x += (w-tw)*{'left':0, 'center':.5, 'right':1}[align]
    y += (h-th)*{'top':0, 'center':.5, 'bottom':1}[valign]
    from .typography import emit_glyph,weight,readability_core
    actual_weight=weight(style_weight if style_weight is not None else (p.text_style_weight if readable else 1.))
    pixels=th*p.size[1]/562.5
    core=readability_core(pixels) if readable else 0.
    overlay=getattr(p,'text_screen_space',False) if screen_space is None else bool(screen_space)
    camera=p.camera
    if overlay:p.camera=(1,0,0)
    use_wobble = (style_id in HAND_WOBBLE_STYLES and readable)
    try:
        for i, pts in enumerate(glyph_contours(text, path)):
            if use_wobble:
                # Subtle organic hand-painted baseline bounce & brush-scale variation per glyph
                h_seed = sum((ord(ch) * (k + 1)) for k, ch in enumerate(f'{id}/{i}'))
                dy_j = ((h_seed % 11) - 5) * 0.0045 * th
                rot = (((h_seed // 11) % 9) - 4) * 0.006
                cx_g = sum(u for u, _ in pts) / max(1, len(pts))
                cy_g = sum(v for _, v in pts) / max(1, len(pts))
                cr, sr = math.cos(rot), math.sin(rot)
                mapped = [
                    [x + (cx_g + (u - cx_g) * cr - (v - cy_g) * sr) * tw,
                     y + dy_j + (cy_g + (u - cx_g) * sr + (v - cy_g) * cr) * th]
                    for u, v in pts
                ]
            else:
                mapped = [[x+u*tw, y+v*th] for u,v in pts]
            emit_glyph(p, mapped, color, id=f'{id}/glyph/{i}', readable=readable, style_weight=actual_weight, core=core)
    finally:
        p.camera=camera
    minimum=p.profile.get('typography',{}).get('minimum_height_pixels',16)
    warnings=[]
    if pixels<minimum:warnings.append(f'Text height {pixels:.1f}px is below recommended {minimum}px; enlarge bounds or shorten text.')
    if not overlay and tuple(camera)!=(1,0,0):warnings.append('Text uses world space; camera motion will move and rescale it. Pass screen_space=True for stationary overlay text.')
    return {'font':path, 'bounds':[x,y,tw,th], 'glyph_height_pixels':pixels,
            'style_weight':actual_weight,'font_weight':1-actual_weight,'core_strength':core,
            'screen_space':overlay,
            'native_typography':bool(readable and p.profile.get('typography')),
            'warnings':warnings}


@contextmanager
def controls(p, **by_kind):
    """Scope native options: with p.controls(fill={'opacity': .5}): ...

    Unsupported controls fail immediately; options are never silently dropped.
    """
    for kind, values in by_kind.items():
        if kind not in p.profile['operations'] or not isinstance(values, dict):
            raise ValueError(f'Unsupported operation/control mapping: {kind}')
        unknown = set(values)-set(p.profile['option_keys'].get(kind, []))
        if unknown:
            raise ValueError(f'{p.style}/{kind}: unsupported controls {sorted(unknown)}')
    old = getattr(p, '_controls', {})
    merged = copy.deepcopy(old)
    for kind, values in by_kind.items():
        merged.setdefault(kind, {}).update(values)
    p._controls = merged
    try:
        yield p
    finally:
        p._controls = old


@contextmanager
def group(p, id, *, translate=(0,0), rotate=0, scale=1, origin=(0,0)):
    """Rigid group of path geometry, glyphs and enriched details; degrees/world units.

    Group geometry must fit on canvas before and after transformation. Pixel sprites
    and native lettering operations are not path geometry and fail explicitly.
    """
    values = (*translate, rotate, scale, *origin)
    if scale <= 0 or not all(math.isfinite(v) for v in values):
        raise ValueError('Group transform must be finite with positive scale')
    start, camera = len(p.ops), p.camera
    p.camera = (1,0,0)
    try:
        yield p
        added = copy.deepcopy(p.ops[start:])
        a = math.radians(rotate); c,s = math.cos(a), math.sin(a)
        z,dx,dy = camera
        for op in added:
            if op['kind'] not in ('fill','stroke'):
                raise ValueError('group supports fill/stroke paths only')
            points = []
            for u,v in op['points']:
                x,y = (u*1000-origin[0])*scale, (v*562.5-origin[1])*scale
                x,y = x*c-y*s+origin[0]+translate[0], x*s+y*c+origin[1]+translate[1]
                points.append([((x-500)*z+500+dx)/1000, ((y-281.25)*z+281.25+dy)/562.5])
            if any(not 0 <= v <= 1 for pt in points for v in pt):
                raise ValueError('Transformed group leaves canvas; adjust content bounds')
            op['points'] = points
            op['id'] = f'{id}/{op["id"]}'
            if 'width' in op:
                op['width'] *= scale*z
        p.ops[start:] = added
    except Exception:
        del p.ops[start:]
        raise
    finally:
        p.camera = camera
