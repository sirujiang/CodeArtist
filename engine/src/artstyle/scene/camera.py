"""Optical camera stage, independent of every style's native paint implementation."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

def rack_focus(image,operations,groups,focus,max_radius=2.8):
    w,h=image.size
    depth=Image.new('L',image.size,230);draw=ImageDraw.Draw(depth)
    for start,end,distance in groups:
        for op in operations[start:end]:
            value=round(distance*255)
            if op['kind']=='fill':draw.polygon([(x*w,y*h) for x,y in op['points']],fill=value)
            elif op['kind']=='stroke':draw.line([(x*w,y*h) for x,y in op['points']],fill=value,width=max(1,round(op.get('width',2)*w/1000)))
    # Feather the circle of confusion across depth boundaries, never change pigments.
    d=np.asarray(depth.filter(ImageFilter.GaussianBlur(5*w/1440)),dtype=float)/255
    radius=np.clip(np.abs(d-focus)/.5,0,1)*max_radius*w/1440
    levels=np.linspace(0,max_radius*w/1440,7);out=np.zeros((h,w,3),float)
    for i,r in enumerate(levels):
        weight=np.maximum(0,1-np.abs(radius-r)/(levels[1]-levels[0]))
        layer=image if i==0 else image.filter(ImageFilter.GaussianBlur(float(r)))
        out+=np.asarray(layer)*weight[...,None]
    return Image.fromarray(np.clip(out,0,255).astype('uint8'))
