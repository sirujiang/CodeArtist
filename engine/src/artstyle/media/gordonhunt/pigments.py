"""Engine pigments implementation; profile data is supplied explicitly."""
"""Dark blue negative spaces, cyan pigment clusters, restrained lime and white accents."""
import math

def resolve_color(role, style):
    return tuple(style['palette'][role])

def pigment_at(role, x, y, style, rng, uv=None):
    family = style['families'].get(role, [role])
    a = style['palette'][family[0]]
    if role == 'orange' and uv is not None:
        target = 'orangeLight' if uv[0] < 0.38 else 'orange' if uv[0] < 0.82 else 'orangeDark'
        b = style['palette'][target]
        mix = rng.uniform(0.55, 0.95)
        return tuple((round(i * (1 - mix) + j * mix) for i, j in zip(a, b)))
    # Smooth, nonperiodic value noise: color neighborhoods, not repeating bands.
    def noise(px, py, cell):
        xx, yy = px / cell, py / cell
        ix, iy = math.floor(xx), math.floor(yy)
        u, v = xx-ix, yy-iy
        u=u*u*(3-2*u);v=v*v*(3-2*v)
        def h(i,j):
            n=(i*374761393+j*668265263+1447)&0xffffffff
            n=((n^(n>>13))*1274126177)&0xffffffff
            return ((n^(n>>16))&0xffffffff)/4294967295
        return (h(ix,iy)*(1-u)+h(ix+1,iy)*u)*(1-v)+(h(ix,iy+1)*(1-u)+h(ix+1,iy+1)*u)*v
    field=.7*noise(x,y,145)+.3*noise(x,y,49)
    pos=max(0,min(len(family)-1,field*(len(family)-1)))
    k=int(pos);f=pos-k
    c=style['palette'][family[k]]
    d=style['palette'][family[min(k+1,len(family)-1)]]
    b=[i*(1-f)+j*f for i,j in zip(c,d)]
    mix=rng.uniform(.55,.85)
    return tuple(round(i*(1-mix)+j*mix) for i,j in zip(a,b))
