"""Reference-native pigment day cycle with distinct warm dawn and violet dusk."""
import math
def palette_at(palette,u):
    u=max(0,min(1,u));dawn=max(0,1-u*2.5)**1.1;dusk=max(0,(u-.5)*2)**1.2
    out={}
    for k,c in palette.items():
        if k in ('navy','dark','deepGreen','wood'):
            a=(70,43,29);b=(45,24,79);wa=dawn*.88;wb=dusk*.92
        elif k in ('sky','sand','cream','white','paleCyan'):
            a=(255,205,100) if k!='sky' else (255,184,76)
            b=(238,151,194) if k!='sky' else (222,136,188)
            wa=dawn*(.85 if k=='sky' else .56);wb=dusk*(.9 if k=='sky' else .68)
        elif k in ('water','cyan','turquoise','lightBlue','blue','blueDark','glass'):
            a={'water':(236,164,62),'cyan':(255,217,112),'turquoise':(211,126,48),'lightBlue':(255,199,101),'blue':(180,101,47),'blueDark':(111,64,55),'glass':(246,195,126)}[k]
            b={'water':(161,100,185),'cyan':(238,165,212),'turquoise':(126,75,165),'lightBlue':(220,146,212),'blue':(105,65,147),'blueDark':(64,37,103),'glass':(205,143,200)}[k]
            wa=dawn*.96;wb=dusk*.96
        elif k in ('orange','orangeLight','orangeDark'):
            a=c;b=c;wa=0;wb=0
        else:a=(135,100,49);b=(93,59,125);wa=dawn*.78;wb=dusk*.84
        out[k]=[round(max(0,min(255,v*(1-wa-wb)+x*wa+y*wb))) for v,x,y in zip(c,a,b)]
    return out
