"""Loaded warm light marks: no tree geometry or decorative outline stamps."""
import math,random
from ...core.contracts import seed_for

def build(p,x,y,r):
    rng=random.Random(seed_for(p.seed,'lashley/painted-lights'))
    for i in range(36):
        side=-1 if i%2 else 1
        cx=x+side*r*rng.uniform(.48,.96);cy=y+r*rng.uniform(-.95,.94)
        radius=r*rng.uniform(.012,.035)
        angle=rng.uniform(-2,2)
        pts=[]
        for j in range(9):
            a=j*math.tau/9;rr=radius*rng.uniform(.7,1.2)
            pts.append((cx+rr*math.cos(a),cy+rr*math.sin(a)*1.4))
        with p.controls(fill={'luminous':True,'angle':angle,'length':5,'spacing':12}):
            p.poly(pts,'light',id=f'detail/lashley/light/{i}')
