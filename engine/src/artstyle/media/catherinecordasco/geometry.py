"""Engine geometry implementation; profile data is supplied explicitly."""
import math

def validate_scene(scene):
    assert scene['schema'] == 'paint.flat-oil.v1'
    assert len({n['id'] for n in scene['nodes']}) == len(scene['nodes'])
    for n in scene['nodes']:
        assert n['kind'] in ('region', 'path', 'text')
        assert all((math.isfinite(v) for p in n['points'] for v in p))

def build_layout(scene, size):
    validate_scene(scene)
    for n in scene['nodes']:
        yield dict(n, points=[(x * size[0], y * size[1]) for x, y in n['points']])
