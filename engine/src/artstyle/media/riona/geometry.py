"""Engine geometry implementation; profile data is supplied explicitly."""
def build_layout(scene, size):
    assert scene['schema'] == 'wet-light.scene.v1'
    for node in sorted(scene['nodes'], key=lambda n: (n.get('layer', 0), n.get('depth', 0))):
        assert node['kind'] in ['wash', 'mass', 'spot']
        yield node
