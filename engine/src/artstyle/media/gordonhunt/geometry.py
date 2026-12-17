"""Engine geometry implementation; profile data is supplied explicitly."""
"""Subject-independent normalized regions, paths and reflective mark fields."""
import math
from PIL import Image, ImageDraw

def validate_scene(scene):
    assert scene['schema'] == 'art.dabs.v1'
    assert len({n['id'] for n in scene['nodes']}) == len(scene['nodes'])
    for n in scene['nodes']:
        assert n['kind'] in ('region', 'path', 'sparkles')
        assert len(n['points']) >= 2
        assert all((math.isfinite(v) for p in n['points'] for v in p))

def build_layout(scene, size):
    validate_scene(scene)
    for n in scene['nodes']:
        q = dict(n)
        q['points'] = [(x * size[0], y * size[1]) for x, y in n['points']]
        yield q

def local_guide(points, size):
    xs, ys = zip(*points)
    x0 = max(0, int(min(xs)))
    y0 = max(0, int(min(ys)))
    x1 = min(size[0], math.ceil(max(xs)) + 1)
    y1 = min(size[1], math.ceil(max(ys)) + 1)
    if x1 <= x0 or y1 <= y0:
        return None
    m = Image.new('L', (x1 - x0, y1 - y0))
    ImageDraw.Draw(m).polygon([(x - x0, y - y0) for x, y in points], fill=255)
    return ((x0, y0), m)
