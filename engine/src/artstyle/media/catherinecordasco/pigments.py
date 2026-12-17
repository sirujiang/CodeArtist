"""Native pigment families with continuous, nonperiodic spatial variation."""
import math


def resolve_color(role, style):
    return tuple(style['palette'][role])


class PigmentField:
    """Seeded finite noise grids; no repeated tiles or coordinate sine waves."""
    def __init__(self, size, rng):
        self.width, self.height = size
        self.layers = []
        for columns, weight in ((6, .6), (17, .28), (47, .12)):
            rows = max(2, round(columns * self.height / self.width))
            grid = [[rng.random() for _ in range(columns+1)] for _ in range(rows+1)]
            self.layers.append((grid, columns, rows, weight))

    def __call__(self, x, y):
        value = 0.0
        for grid, columns, rows, weight in self.layers:
            gx = min(columns-1e-9, max(0, x/self.width*columns))
            gy = min(rows-1e-9, max(0, y/self.height*rows))
            ix, iy = math.floor(gx), math.floor(gy)
            u, v = gx-ix, gy-iy
            u, v = u*u*(3-2*u), v*v*(3-2*v)
            upper = grid[iy][ix]*(1-u)+grid[iy][ix+1]*u
            lower = grid[iy+1][ix]*(1-u)+grid[iy+1][ix+1]*u
            value += (upper*(1-v)+lower*v)*weight
        return value


def pigment(role, x, y, style, rng, field):
    colors = style['families'].get(role, [role])
    a = resolve_color(role, style)
    position = field(x, y)*(len(colors)-1)
    lo = int(position)
    hi = min(lo+1, len(colors)-1)
    fraction = position-lo
    left, right = resolve_color(colors[lo], style), resolve_color(colors[hi], style)
    b = tuple(v*(1-fraction)+z*fraction for v,z in zip(left,right))
    mix = rng.uniform(.22,.72)
    return tuple(int(v*(1-mix)+z*mix) for v,z in zip(a,b))
