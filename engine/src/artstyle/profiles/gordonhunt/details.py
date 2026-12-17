"""Reference-derived surface details owned by this style, independent of scene subject."""
import math
import numpy as np

def build(p,x,y,r):
    def path(points,w,col,key):p.line(points,w,col,id='detail/'+key)
    import random
    rng = random.Random(109)
    for k in range(160):
        xx = rng.uniform(-55, 55)
        yy = rng.uniform(-53, 53)
        if (xx / 57) ** 2 + (yy / 56) ** 2 > 1:
            continue
        path([[x + xx, y + yy], [x + xx + 3 + 4 * rng.random(), y + yy - 0.7]], rng.uniform(0.8, 2.1), ['blue', 'turquoise', 'cyan', 'blueDark', 'water'][k % 5], f'waterdab{k}')
    for k in range(30):
        a = k * 2.4
        rr = 12 + k % 9 * 5
        xx = x + math.cos(a) * rr
        yy = y + math.sin(a) * rr
        path([[xx, yy], [xx + 2, yy - 0.4]], 1.2, 'paleCyan', f'glint{k}')
