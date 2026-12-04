"""Different subjects and camera distances, all using the Gordon Hunt engine."""
from render_covers import *
OUT=Path(__file__).parent/'v2'
OUT.mkdir(exist_ok=True)

def varied(name):
 rng=random.Random(604);ops=[]
 def area(q,c,**options):
  q=[[max(0,min(1,float(x))),max(0,min(1,float(y)))] for x,y in q]
  opts=dict(brush='mass',length=24,width=9,coverage=3.1);opts.update(options)
  ops.append(dict(id=f'paint/{len(ops)}',kind='fill',points=q,pigment=f'fit_{c}',options=opts))
 def line(q,c,w=2,**options):
  q=[[max(0,min(1,float(x))),max(0,min(1,float(y)))] for x,y in q]
  ops.append(dict(id=f'paint/{len(ops)}',kind='stroke',points=q,width=w,pigment=f'fit_{c}',options=options))
 def oval(x,y,rx,ry,c,a=0,**opts):
  area([(x+rx*math.cos(t)*math.cos(a)-ry*math.sin(t)*math.sin(a),y+rx*math.cos(t)*math.sin(a)+ry*math.sin(t)*math.cos(a)) for t in np.linspace(0,math.tau,40,endpoint=False)],c,**opts)
 def sparks(q,count=300,size=3):area(q,7,sparkles=True,count=count,mark_size=size,shoulder='fit_1')
 def petalflower(x,y,r):
  oval(x,y,r*.83,r*1.25,3,length=18,width=7)
  for ring,num in [(1,9),(.65,7),(.36,5)]:
   for j in range(num):
    a=j*math.tau/num+.22;cx=x+math.cos(a)*r*.55*ring;cy=y+math.sin(a)*r*.8*ring
    oval(cx,cy,r*.44*ring,r*.62*ring,rng.choice([0,1,7,11]),a,length=16,width=6)
  oval(x,y,r*.16,r*.22,8,length=7,width=3)
  for j in range(12):
   a=rng.random()*math.tau;oval(x+math.cos(a)*r*.12,y+math.sin(a)*r*.18,.002,.003,7,length=4,width=2)
 if name=='01_white':
  # Macro still life: the flowers dominate, with no horizon or landscape.
  area([(0,0),(1,0),(1,1),(0,1)],1,length=52,width=19)
  area([(0,0),(.35,0),(.25,1),(0,1)],0,length=65,width=17,angle=1.5)
  area([(.40,0),(1,0),(1,1),(.87,1)],2,length=38,width=12,alpha=145)
  oval(.76,.96,.23,.065,3,length=30,width=7)
  for x,y in [(.56,.37),(.77,.29),(.86,.58),(.51,.67),(.70,.57)]:
   line([(.73,1),(.69,.83),(x,y)],5,4,alpha=210)
  for x,y,a in [(.46,.63,-.5),(.81,.81,-.9),(.62,.77,.5),(.93,.36,.6),(.59,.19,-.8)]:
   oval(x,y,.073,.024,4,a,length=21,width=6)
   line([(x-.045*math.cos(a),y-.045*math.sin(a)),(x+.045*math.cos(a),y+.045*math.sin(a))],2,1)
  for x,y,r in [(.56,.37,.11),(.77,.29,.125),(.86,.58,.13),(.51,.67,.095),(.70,.57,.12)]:petalflower(x,y,r)
 elif name=='02_teal':
  # Elevated wide coastal view: a curved cliff occupies the left, open sea right.
  area([(0,0),(1,0),(1,1),(0,1)],1,length=48,width=15)
  area([(0,.22),(1,.24),(1,1),(0,1)],4,brush='water',length=35,width=7)
  for j in range(26):
   y=.23+j*.031;c=[2,3,4,5,3,4][j%6]
   area([(0,y),(1,y+.014),(1,y+.046),(0,y+.031)],c,length=31,width=5,alpha=170)
  land=[(0,.20),(.12,.23),(.18,.30),(.31,.34),(.42,.44),(.45,.53),(.39,.59),(.27,.65),(.20,.8),(.13,.94),(0,1)]
  area(land,6,length=25,width=11)
  area([(0,.20),(.12,.23),(.18,.30),(.31,.34),(.4,.44),(.41,.5),(.34,.55),(.23,.6),(.14,.76),(0,.9)],9,length=18,width=10)
  line([(.18,.3),(.31,.34),(.42,.44),(.45,.53),(.39,.59),(.27,.65),(.20,.8),(.13,.94)],11,9)
  line([(.19,.31),(.32,.36),(.44,.45),(.47,.54),(.40,.61),(.29,.67),(.22,.82),(.15,.95)],2,7)
  for j in range(90):
   x=rng.uniform(.015,.27);y=rng.uniform(.31,.57)
   if x>.08+(y-.3)*.8:continue
   oval(x,y,.014,.012,rng.choice([8,9,10]),length=12,width=5)
  for x,y in [(.14,.36),(.20,.42),(.27,.47)]:
   area([(x,y),(x+.034,y),(x+.034,y+.025),(x,y+.025)],7,length=9,width=3)
   area([(x-.004,y),(x+.015,y-.012),(x+.038,y)],11,length=8,width=3)
  sparks([(.47,.29),(.99,.28),(.98,1),(.40,1)],1400,2.4)
  # One tiny sail creates scale without becoming the subject.
  x,y=.77,.59;line([(x,y-.06),(x,y+.008)],6,.8)
  area([(x-.002,y-.06),(x-.029,y),(x-.002,y)],7,length=8,width=2)
  line([(x-.024,y+.01),(x+.019,y+.01)],6,3)
 elif name=='03_lilac':
  # Eye-level garden path: receding arches and masses of lilac blossom.
  area([(0,0),(1,0),(1,1),(0,1)],2,length=38,width=12)
  area([(.35,0),(.8,0),(.68,.65),(.48,.64)],0,length=42,width=15)
  area([(0,.56),(1,.54),(1,1),(0,1)],5,length=23,width=10)
  area([(.59,.49),(.66,.5),(.61,.66),(.72,.80),(.90,1),(.42,1),(.49,.81),(.46,.71),(.56,.59)],1,length=28,width=9)
  for x,side in [(.15,1),(.9,-1),(.31,1),(.77,-1)]:
   line([(x,.91),(x+.025*side,.45),(x+.08*side,.13)],6,17 if x in (.15,.9) else 8)
   line([(x+.025*side,.45),(x+.19*side,.21),(x+.25*side,.17)],5,7)
  for j in range(210):
   x=rng.random();y=rng.uniform(0,.60)
   if .39<x<.73 and y>.12:continue
   r=rng.uniform(.008,.035)
   oval(x,y,r,r*.65,rng.choice([1,2,3,8,9,10]),length=12,width=7)
  # Beds deepen at the near edge, leaving the bending path readable.
  for j in range(140):
   x=rng.choice([rng.uniform(0,.41),rng.uniform(.84,1)]);y=rng.uniform(.64,1)
   line([(x,y+.06),(x,y)],6,1.2)
   for k in range(3):oval(x+rng.uniform(-.009,.009),y-k*.012,.011,.009,rng.choice([2,8,9,10,7]),length=8,width=4)
  sparks([(.47,.69),(.61,.65),(.88,1),(.44,1)],70,3)
 else:
  # Close, oblique tabletop: sunlit citrus, ceramic pitcher and painted shadows.
  area([(0,0),(1,0),(1,1),(0,1)],1,length=45,width=18)
  area([(0,0),(.34,0),(.34,.57),(0,.65)],0,length=42,width=14)
  line([(.12,0),(.12,.61)],8,9);line([(0,.27),(.34,.25)],8,8)
  area([(0,.63),(1,.52),(1,1),(0,1)],2,length=42,width=12,angle=.12)
  area([(.44,.67),(.73,.68),(1,.97),(.74,1)],5,length=31,width=9,alpha=170)
  area([(.55,.73),(.91,.71),(1,.88),(.63,.95),(.4,.85)],0,length=32,width=10)
  # Pitcher handle is drawn before the opaque body.
  ring=[(.79+.10*math.cos(a),.43+.15*math.sin(a)) for a in np.linspace(-1.5,1.5,40)]
  line(ring,8,18);line(ring,0,8)
  area([(.64,.22),(.79,.23),(.77,.34),(.81,.64),(.78,.73),(.62,.74),(.57,.65),(.61,.35)],8,length=22,width=8)
  area([(.64,.24),(.71,.25),(.69,.68),(.63,.70),(.61,.63)],7,length=20,width=7)
  area([(.75,.27),(.79,.26),(.78,.39),(.81,.64),(.77,.71),(.73,.70)],10,length=19,width=7)
  line([(.63,.23),(.69,.2),(.8,.22)],0,9)
  oval(.47,.83,.19,.06,6,length=26,width=7)
  oval(.47,.81,.19,.06,8,length=23,width=8)
  oval(.47,.8,.16,.045,1,length=20,width=7)
  for x,y,r in [(.39,.74,.065),(.52,.74,.077),(.58,.84,.06)]:
   oval(x,y,r,r*1.65,4,length=16,width=8)
   oval(x-.01,y-.025,r*.82,r*1.28,3,length=13,width=6)
   oval(x-.018,y-.045,r*.42,r*.47,2,length=10,width=5)
   line([(x,y-r*1.6),(x+.005,y-r*1.78)],6,2)
  # A cut orange with radial segments supplies a clear citrus cue.
  x,y=.28,.86;oval(x,y,.071,.10,7,length=13,width=5);oval(x,y,.061,.087,3,length=11,width=5)
  for j in range(9):
   a=j*math.tau/9
   line([(x,y),(x+.057*math.cos(a),y+.079*math.sin(a))],1,1.7)
  oval(x,y,.007,.009,7,length=5,width=2)
 return dict(schema='artstyle.document.v1',size=list(SIZE),color_model=model(PALETTES[name]),operations=ops)

if __name__=='__main__':
 manifest=[]
 for name in PALETTES:
  doc=varied(name);start=time.time();im=render_document(doc,'gordonhunt',seed=604).image.convert('RGB')
  im.save(OUT/(name+'.png'));im.save(OUT/(name+'.webp'),quality=94)
  (OUT/(name+'.document.json')).write_text(json.dumps(doc),encoding='utf-8')
  manifest.append(dict(name=name,size=list(SIZE),style='gordonhunt',seconds=round(time.time()-start,2)))
  print(manifest[-1],flush=True)
 (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
