"""Reusable irregular ink contours, flat pigments and letterpress typography."""
from pathlib import Path
import json,math
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
class Canvas:
    def __init__(self,size,seed=71):
        self.w,self.h=size;self.rng=np.random.default_rng(seed)
        self.style=json.loads(Path(__file__).with_name('style.json').read_text());self.colors=self.style['palette']
        self.image=Image.new('RGB',size,tuple(self.colors['blue']))
    def color(self,c):return tuple(self.colors[c]) if isinstance(c,str) else tuple(c)
    def crooked(self,points,closed=False):
        p=list(points)
        if closed:p.append(p[0])
        out=[];phase=float(self.rng.uniform(0,6.28));distance=0
        for a,b in zip(p,p[1:]):
            dx=b[0]-a[0];dy=b[1]-a[1];length=math.hypot(dx,dy)
            for t in np.linspace(0,1,max(2,int(length/3)),endpoint=False):
                u=distance+t*length;wav=self.style['wobble']*(math.sin(u*.053+phase)+.35*math.sin(u*.17+phase))
                out.append((a[0]+dx*t-dy/max(1,length)*wav,a[1]+dy*t+dx/max(1,length)*wav))
            distance+=length
        out.append(out[0] if closed else p[-1]);return out
    def shape(self,points,color,width=None):
        pts=self.crooked(points,True);d=ImageDraw.Draw(self.image)
        ox,oy=self.style['registration_offset'];d.polygon([(x+ox,y+oy) for x,y in pts],fill=self.color(color))
        w=width or self.style['outline_width']
        if getattr(self, "fine_ink", False):
            # Small insets share the enclosing silhouette's key line.
            detail = min(max(axis)-min(axis) for axis in zip(*pts))
            if detail < max(6, 0.019*self.w) or color == "black":
                d.polygon(pts,fill=self.color(color))
                return
            w = max(1, min(w, self.w/410))
        for i in range(len(pts)-1):d.line([pts[i],pts[i+1]],fill=self.color('black'),width=max(2,round(w+.75*math.sin(i*.15))))
    def line(self,points,color='black',width=4):
        ImageDraw.Draw(self.image).line(self.crooked(points),fill=self.color(color),width=width,joint='curve')
    def oval(self,box,color,width=4):
        x0,y0,x1,y1=box
        self.shape([((x0+x1)/2+(x1-x0)/2*math.cos(t),(y0+y1)/2+(y1-y0)/2*math.sin(t)) for t in np.linspace(0,math.tau,70,endpoint=False)],color,width)
    def dot(self,x,y,r=4):
        d=ImageDraw.Draw(self.image);pts=[(x+r*math.cos(t)*(1+.15*math.sin(t*3)),y+r*math.sin(t)) for t in np.linspace(0,math.tau,15)]
        d.polygon(pts,fill=self.color('black'))
    def lettering(self,text,xy,size,color='yellow',outline=3,tilt=4,font_path=None):
        font=ImageFont.truetype(font_path or 'C:/Windows/Fonts/arialbd.ttf',size);x,y=xy
        for ch in text:
            advance=font.getlength(ch)
            if ch!=' ':
                tile=Image.new('RGBA',(int(advance)+22,size+32));d=ImageDraw.Draw(tile)
                d.text((10,0),ch,font=font,fill=self.color(color),stroke_width=outline,stroke_fill=self.color('black'))
                tile=tile.rotate(float(self.rng.uniform(-tilt,tilt)),Image.Resampling.BICUBIC,expand=True)
                self.image.paste(tile,(int(x),int(y+self.rng.uniform(-3,3))),tile)
            x+=advance*.98
    def japanese(self,text,xy,size,color='black',outline=0,vertical=False,distort=1,font_path=None):
        font=ImageFont.truetype(font_path or 'C:/Windows/Fonts/YuGothB.ttc',size);x,y=xy
        for ch in text:
            tile=Image.new('RGBA',(size+40,size+48));d=ImageDraw.Draw(tile)
            d.text((18,8),ch,font=font,anchor='lt',fill=self.color(color),stroke_width=outline,stroke_fill=self.color('black'))
            a=np.array(tile);phase=self.rng.uniform(0,6.28)
            shear=self.rng.uniform(-.07,.07)*distort
            for row in range(a.shape[0]):
                shift=int(distort*2.2*math.sin(row*.075+phase)+shear*(row-size/2))
                a[row]=np.roll(a[row],shift,axis=0)
            tile=Image.fromarray(a)
            tile=tile.resize((int(tile.width*self.rng.uniform(.87,1.06)),int(tile.height*self.rng.uniform(.92,1.08))),Image.Resampling.BICUBIC)
            tile=tile.rotate(float(self.rng.uniform(-4,4)*distort),Image.Resampling.BICUBIC,expand=True)
            self.image.paste(tile,(int(x),int(y)),tile)
            if vertical:y+=size*1.27
            else:x+=size*.98
    def finish(self):
        # Uneven offset ink density, rubbed paper and a slightly soft old scan.
        self.image=self.image.filter(ImageFilter.GaussianBlur(.55))
        self.image=self.image.resize((650,910),Image.Resampling.LANCZOS).resize((self.w,self.h),Image.Resampling.BILINEAR)
        a=np.asarray(self.image,float)
        def field(step):
            coarse=self.rng.integers(0,256,(max(2,self.h//step),max(2,self.w//step)),dtype=np.uint8)
            return np.asarray(Image.fromarray(coarse).resize((self.w,self.h),Image.Resampling.BILINEAR),float)/255
        small=field(3);medium=field(18);broad=field(100)
        # Pigment thinning varies in patches, instead of equal digital noise everywhere.
        wear=np.clip((small-.52)*.50+(medium-.45)*.18,0,.26)
        paper=np.array([190,215,205])
        a=a*(1-wear[:,:,None])+paper*wear[:,:,None]
        a+=(small[:,:,None]-.5)*24+(broad[:,:,None]-.5)*12
        a+=self.rng.normal(0,3,(self.h,self.w,1))
        self.image=Image.fromarray(np.uint8(np.clip(a,0,255)))
        d=ImageDraw.Draw(self.image,'RGBA')
        for _ in range(90):
            x=int(self.rng.integers(self.w));y=int(self.rng.integers(self.h));length=int(self.rng.integers(2,12))
            d.line((x,y,x+length,y-1),fill=(219,230,210,70),width=1)
        for x in (7,self.w-9):
            for y in range(0,self.h,5):
                if self.rng.random()<.65:d.line((x,y,x+self.rng.uniform(-2,2),y+7),fill=(191,220,213,85),width=2)
