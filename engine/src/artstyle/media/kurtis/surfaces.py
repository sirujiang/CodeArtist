"""Continuous cloud banks and quiet object paint for semantic scene rendering."""
import numpy as np
from PIL import Image, ImageDraw, ImageColor, ImageFilter


def sky(image, points, style, seed, source=None):
    """Native cloud paint and silver scumbling, lit by scene-owned geometry."""
    import random
    from .brush import oil_dab

    w,h=image.size
    unit=w/1000
    mask=Image.new('L',image.size)
    ImageDraw.Draw(mask).polygon([(x*w,y*h) for x,y in points],fill=255)
    rng=np.random.default_rng(seed)
    r=random.Random(seed)
    yy,xx=np.mgrid[:h,:w]
    field=np.zeros((h,w))
    # Same layered turbulence as the reference, in canvas coordinates so
    # adjoining sky shapes receive the same continuous paint field.
    for rows,cols,gain in [(5,9,.52),(13,23,.28),(35,65,.14),(85,160,.06)]:
        noise=Image.fromarray(rng.integers(0,256,(rows,cols),dtype=np.uint8))
        field+=np.asarray(noise.resize((w,h),Image.Resampling.BICUBIC),float)/255*gain
    warped=np.clip(yy+(np.sin(xx/w*11)*18*unit).astype(int),0,h-1)
    field=field[warped,xx]
    palette=np.asarray([ImageColor.getrgb(c) for c in style['palette']['sky']],float)
    density=np.clip((field-.36)*2.7,0,1)
    base=palette[1]*(1-yy[...,None]/h*.35)+palette[3]*(yy[...,None]/h*.35)
    base=base*(1-density[...,None]*.68)+palette[0]*density[...,None]*.68
    near=np.zeros((h,w))
    if source:
        near=np.exp(-(((xx/w-source['x'])/.22)**2+((yy/h-source['y'])/.24)**2))
    # Lavender-grey air across the distance, with a cool, broken cloud bank.
    mist = np.clip(.55*yy/h + .34*(field-.45), 0, .55)
    base += (palette[3]-base)*mist[...,None]
    base += (field[...,None]-.5)*np.array([73,64,69])
    base += near[...,None]*np.array([26,30,30])
    gy,gx=np.gradient(field)
    edge=np.clip((np.abs(gx)+np.abs(gy))*95*unit,0,1)*near
    rim=edge*np.clip(1-abs(density-.4)*2,0,1)
    shimmer=style['palette']['sky_shimmer']
    silver=np.asarray(ImageColor.getrgb(shimmer[2]))
    base=base*(1-rim[...,None]*.48)+silver*rim[...,None]*.48
    # Expose only a few silver rims, preserving deep colour under the light.
    base += (rim[...,None]-.5*near[...,None])*8
    canvas=Image.fromarray(np.uint8(base.clip(0,255)))
    for _ in range(max(200,round(w*h*.035))):
        x=r.randrange(w);y=r.randrange(h)
        colour='#%02x%02x%02x'%tuple(np.clip(base[y,x]+r.uniform(-10,12),0,255).astype(int))
        oil_dab(canvas,x,y,max(1,r.uniform(3,17)*unit),max(.5,r.uniform(1,3)*unit),colour,r.uniform(-.65,.1),r)
    for _ in range(max(100,round(w*h*.025))):
        x=r.randrange(w);y=r.randrange(h)
        strength=float(edge[y,x]) * .65
        if strength<.18 or r.random()>min(.9,strength):continue
        colour=shimmer[r.randrange(2,6) if near[y,x]>.4 else r.randrange(3)]
        oil_dab(canvas,x,y,max(1,r.uniform(1.2,5.5)*unit),max(.5,r.uniform(.7,1.5)*unit),colour,r.uniform(-.85,-.1),r)
    if source:
        radius=max(1,source['radius']*w)
        distance=(xx-source['x']*w)**2+(yy-source['y']*h)**2
        arr=np.asarray(canvas,float)
        glow=np.asarray(ImageColor.getrgb(style['palette']['moon_core'][1]))
        for spread,gain in [(3.8,.13),(1.8,.21),(.9,.22)]:
            halo=np.exp(-distance/(radius*spread)**2)*gain
            arr=arr*(1-halo[...,None])+glow*halo[...,None]
        canvas=Image.fromarray(np.uint8(arr.clip(0,255)))
    image.paste(canvas,(0,0),mask)


def aerial_palette(colours, look, style):
    """Compress architectural values into the night air before laying oil."""
    surface = look.get('surface')
    strength = {'architecture': .40, 'vegetation': .28, 'ground': .18,
                'food': .26, 'cloth': .22, 'character': .16}.get(surface, 0)
    if not strength or look.get('color_role') in ('text', 'eye'):
        return colours
    if look.get('depth') == 'foreground':
        strength *= .25
    elif look.get('depth') == 'background':
        strength = max(.48, strength)
    air = np.array(ImageColor.getrgb(style['palette']['sky'][1]), float)
    result = []
    for colour in colours:
        rgb = np.array(ImageColor.getrgb(colour), float)
        result.append('#%02x%02x%02x' % tuple(np.rint(rgb + strength*(air-rgb)).astype(int)))
    return result


def light(image, points, colours):
    """A solid light core and restrained local scatter; structural parts never glow."""
    w,h=image.size
    mask=Image.new('L',image.size)
    ImageDraw.Draw(mask).polygon([(x*w,y*h) for x,y in points],fill=255)
    box=mask.getbbox()
    if not box:return
    rgb=np.asarray([ImageColor.getrgb(c) for c in colours],float)
    core=rgb[np.argmax(rgb.mean(axis=1))]
    radius=max(.6,min(box[2]-box[0],box[3]-box[1])*.5)
    arr=np.asarray(image,float)
    warm=rgb[len(rgb)//2]
    for scale,gain in [(2.5,.65),(.8,.32)]:
        halo=np.asarray(mask.filter(ImageFilter.GaussianBlur(radius*scale)),float)/255
        outside=1-np.asarray(mask,float)/255
        arr+=halo[...,None]*outside[...,None]*warm*gain
    image.paste(Image.fromarray(np.uint8(arr.clip(0,255))))
    image.paste(tuple(np.rint(core).astype(int)),(0,0,w,h),mask.point(lambda a:round(a*.28)))
