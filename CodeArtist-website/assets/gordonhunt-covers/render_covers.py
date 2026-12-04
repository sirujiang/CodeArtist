"""Four cover compositions; Gordon Hunt native engine, no post-render filters."""
from pathlib import Path
import sys, math, random, json, time
import numpy as np
import cv2

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'src'))
from artstyle import render_document

OUT = Path(__file__).parent
SIZE = (1600, 900)
# Theme pigments are bound before native painting; brush implementation is unchanged.
PALETTES = {
 '01_white': ['#f7f6ef','#eeeee8','#dce5e4','#c6d8d9','#9ebec6','#6e9da9','#476f82','#ffffff','#e9daca','#becfce','#b0c4d0','#f2e9da'],
 '02_teal': ['#d7eeeb','#b2e0de','#84d4d1','#54bdbb','#279eaa','#167c92','#155064','#fff9df','#d9e9ce','#597d67','#8fb49b','#e8d9b7'],
 '03_lilac': ['#f4e8ef','#e7d2e7','#c9b8dc','#a694c7','#8079b0','#626994','#4c5276','#fff5e8','#ecc6d5','#a86594','#c689b0','#edc6b2'],
 '04_amber': ['#fff0c8','#f6d584','#edb958','#e89538','#d7722c','#ad522d','#743e37','#fff9da','#f5d9a8','#a17b57','#d09356','#f3b96d'],
}

def model(hexes):
 rgb=[[int(h[i:i+2],16) for i in (1,3,5)] for h in hexes]
 lab=cv2.cvtColor(np.array(rgb,np.float32)[None]/255,cv2.COLOR_RGB2LAB)[0]
 neighbors=[]
 for i in range(len(rgb)):
  ids=np.argsort(np.linalg.norm(lab-lab[i],axis=1))[:3].tolist()
  neighbors.append({'indices':ids,'weights':[.72,.19,.09]})
 return dict(schema='artstyle.color-model.v1',rgb=rgb,lab=lab.tolist(),weights=[1/len(rgb)]*len(rgb),neighbors=neighbors,background_index=0)

def scene(theme):
 rng=random.Random(322);ops=[]
 def add(kind,c,**kw):
  if 'points' in kw:kw['points']=[[max(0.,min(1.,float(x))),max(0.,min(1.,float(y)))] for x,y in kw['points']]
  ops.append(dict(id=f'cover/{len(ops):05}',kind=kind,pigment=f'fit_{c}',**kw))
 def area(pts,c,**opts):
  add('fill',c,points=pts,options=dict(brush='water',coverage=2.5,**opts))
 def oval(x,y,rx,ry,c,**opts):
  area([(x+rx*math.cos(a),y+ry*math.sin(a)) for a in np.linspace(0,math.tau,32,endpoint=False)],c,**opts)
 def line(pts,c,width=2,**opts):add('stroke',c,points=pts,width=width,options=opts)
 def spark(pts,count,size=3):
  add('fill',7,points=pts,options=dict(sparkles=True,count=count,mark_size=size,shoulder='fit_1'))
 # A quiet, generously proportioned sky gives the website flexible text space.
 area([(0,0),(1,0),(1,1),(0,1)],0,length=68,width=24)
 for j in range(14):
  y=rng.uniform(.08,.37); x=rng.uniform(.02,.94)
  line([(x,y),(min(1,x+rng.uniform(.06,.22)),y+rng.uniform(-.004,.004))],rng.choice([0,1,7]),rng.uniform(3,10),alpha=100)
 horizon=.39 if theme!='03_lilac' else .45
 area([(0,horizon),(1,horizon-.012),(1,1),(0,1)],3,length=34,width=8)
 # Separate shallow water, darker swells and luminous passages using pigment masses.
 for j in range(12):
  y=horizon+j*(1-horizon)/12
  pts=[(i/14,y+.012*math.sin(i*.62+j)) for i in range(15)]
  pts += [(1,y+.09),(0,y+.09)]
  c=([2,3,4,3,2,3,4,5,4,3,4,5][j] if theme!='01_white' else [1,2,2,3,2,1,2,3,4,3,2,3][j])
  area(pts,c,length=24+j*2,width=5+j*.3)
 # A reflection path widens naturally toward the viewer, slightly off centre.
 cx=.67 if theme!='02_teal' else .59
 area([(cx-.035,horizon),(cx+.045,horizon),(cx+.24,1),(cx-.21,1)],1,length=24,width=5,alpha=145)
 for j in range(280):
  y=rng.uniform(horizon+.025,1); x=rng.random();depth=(y-horizon)/(1-horizon)
  length=rng.uniform(.006,.028)*(0.45+depth)
  c=rng.choice([1,2,4,5,7]);a=150 if c==7 else 110
  line([(x,y),(min(1,x+length),y+rng.uniform(-.003,.003))],c,rng.uniform(.6,2.6)*(1+depth),alpha=a)
 spark([(cx-.07,horizon+.025),(cx+.07,horizon+.025),(cx+.28,1),(cx-.25,1)],1050,3.4)
 spark([(0,horizon+.04),(1,horizon+.04),(1,1),(0,1)],260,2.1)
 if theme=='01_white':
  # Small pearl-white sails, not a central product-like focal point.
  for x,y,s in [(.75,.55,1),(.89,.47,.46)]:
   line([(x,y-.12*s),(x,y+.008)],6,1.0)
   area([(x-.006,y-.115*s),(x-.065*s,y-.005),(x-.006,y-.005)],7,length=12,width=4)
   area([(x+.002,y-.075*s),(x+.041*s,y-.007),(x+.002,y-.007)],1,length=12,width=4)
   area([(x-.049*s,y+.008),(x+.045*s,y+.008),(x+.028*s,y+.022*s),(x-.032*s,y+.022*s)],5,length=13,width=3)
 elif theme=='02_teal':
  # Headlands frame the cove without consuming the quiet centre-left.
  area([(0,.33),(.07,.35),(.17,.42),(.22,.48),(.13,.49),(0,.46)],9,length=22,width=10)
  area([(1,.29),(.94,.34),(.89,.4),(.81,.45),(.88,.49),(1,.47)],6,length=23,width=10)
  line([(.81,.45),(.88,.49),(1,.47)],11,5,alpha=215)
  for j in range(50):
   x=rng.uniform(.88,1);y=rng.uniform(.37,.46)
   line([(x,y),(x+.014,y-.005)],rng.choice([9,10,8]),rng.uniform(2,6),alpha=200)
 else:
  # Foreground flowers are built from the same native loaded dabs as the water.
  pink=theme=='03_lilac'
  flowers=[(.75,.67,.055),(.89,.76,.069),(.97,.61,.05),(.67,.84,.048),(.86,.94,.052)] if pink else [(.76,.69,.043),(.91,.63,.055),(.94,.88,.06),(.65,.91,.043)]
  for x,y,r in flowers:
   line([(x-.018,1.05),(x-.01,y+.14),(x,y)],6,3,alpha=215)
   oval(x-.03,y+.15,.028,.009,5,angle=-.6,length=16,width=5)
   if pink:
    for j in range(25):
     a=rng.random()*math.tau;rr=r*math.sqrt(rng.random());xx=x+rr*math.cos(a);yy=y+rr*1.35*math.sin(a)
     for k in range(4):
      an=k*math.tau/4+.3;oval(xx+.006*math.cos(an),yy+.01*math.sin(an),.0065,.009,rng.choice([1,2,8,9,10]),length=9,width=4)
     oval(xx,yy,.002,.003,7,length=4,width=2)
   else:
    for k in range(7):
     a=k*math.tau/7;oval(x+r*.5*math.cos(a),y+r*.7*math.sin(a),r*.42,r*.58,rng.choice([1,2,3,8,11]),length=18,width=7)
    oval(x,y,r*.2,r*.26,6,length=8,width=4)
    for k in range(8):
     a=rng.random()*math.tau;oval(x+r*.14*math.cos(a),y+r*.2*math.sin(a),.002,.003,2,length=3,width=2)
  if not pink:
   oval(.68,.28,.032,.057,7,length=20,width=7)
 return dict(schema='artstyle.document.v1',size=list(SIZE),color_model=model(PALETTES[theme]),operations=ops)

if __name__=='__main__':
 manifest=[]
 for name in PALETTES:
  start=time.time();doc=scene(name)
  result=render_document(doc,'gordonhunt',seed=322)
  im=result.image.convert('RGB');im.save(OUT/(name+'.png'));im.save(OUT/(name+'.webp'),quality=94)
  (OUT/(name+'.document.json')).write_text(json.dumps(doc),encoding='utf-8')
  manifest.append(dict(name=name,style='gordonhunt',size=list(SIZE),seed=322,operations=len(doc['operations']),seconds=round(time.time()-start,2)))
  print(manifest[-1],flush=True)
 (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
