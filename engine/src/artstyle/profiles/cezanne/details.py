"""Reference-owned enrichment of any target surface, using native materials."""
import math


def build(p, x, y, r):
    """A small native primrose cluster: leaves, five-petal flowers, ochre eyes."""
    # Leaves fan out around the base of the cluster.
    for k in range(6):
        a = -2.55 + k * 0.55
        dx = math.cos(a) * r * 0.42
        dy = math.sin(a) * r * 0.30 + r * 0.18
        p.ell(x + dx, y + dy, r * 0.36, r * 0.13,
              'green' if k % 2 else 'lettuce', angle=math.degrees(a),
              mat='leaf', id=f'detail/leaf{k}')

    # A loose spray of blossoms, not a radial kaleidoscope.
    flowers = [(-0.34, -0.46, 0.88), (0.02, -0.62, 1.0), (0.38, -0.42, 0.86),
               (-0.16, -0.18, 0.94), (0.26, -0.14, 0.82)]
    petals = ('rose', 'pinklight', 'cream', 'pinklight', 'rose')
    for i, (dx, dy, s) in enumerate(flowers):
        cx = x + dx * r
        cy = y + dy * r
        rr = r * 0.25 * s
        for j in range(5):
            a = -math.pi / 2 + j * math.tau / 5 + i * 0.23
            px = cx + math.cos(a) * rr * 0.62
            py = cy + math.sin(a) * rr * 0.55
            p.ell(px, py, rr * 0.58, rr * 0.40,
                  petals[(i + j) % len(petals)], angle=math.degrees(a),
                  mat='flower', id=f'detail/petal{i}_{j}')
        p.ell(cx, cy, rr * 0.20, rr * 0.20,
              'yellow' if i % 2 else 'golden',
              id=f'detail/pollen{i}')

    # A few darker leaf notes anchor the cluster, like the painting's deep green.
    for k in range(3):
        a = -2.1 + k * 0.8
        p.ell(x + math.cos(a) * r * 0.55, y + math.sin(a) * r * 0.36,
              r * 0.30, r * 0.09, 'deepgreen', angle=math.degrees(a),
              mat='leaf', id=f'detail/deepleaf{k}')
