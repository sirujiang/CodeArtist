"""Reusable floral gouache shapes in normalized coordinates; no scene layout."""
import math
def leaf(cx,cy,rx,ry,angle,pigment='green'):
    pts=[]
    for i in range(40):
        t=i*math.tau/40;x=rx*math.cos(t);y=ry*math.sin(t)*abs(math.sin(t))**.25
        pts.append([cx+x*math.cos(angle)-y*math.sin(angle),cy+x*math.sin(angle)+y*math.cos(angle)])
    return {'kind':'fill','points':pts,'pigment':pigment,'options':{}}
def flower(cx,cy,r,pigment='pink',center='cream',petals=6,aspect=1):
    pts=[]
    for i in range(120):
        a=math.tau*i/120
        delta=(a+math.pi/petals)%(math.tau/petals)-math.pi/petals
        rr=r*(.57*math.cos(delta)+math.sqrt(max(0,.44**2-(.57*math.sin(delta))**2)))
        pts.append([cx+rr*math.cos(a),cy+rr*math.sin(a)*aspect])
    ops=[{'kind':'fill','points':pts,'pigment':pigment,'options':{}}]
    def dot(x,y,size,color):return {'kind':'ellipse','box':[x-size,y-size*aspect,x+size,y+size*aspect],'pigment':color,'options':{}}
    ops.append(dot(cx,cy,r*.32,center));ops.append(dot(cx,cy,r*.12,'rose'))
    for j in range(petals):
        a=j*math.tau/petals
        ops.append({'kind':'stroke','points':[[cx+r*.52*math.cos(a),cy+r*.52*math.sin(a)*aspect],[cx+r*.72*math.cos(a),cy+r*.72*math.sin(a)*aspect]],'width':1.5,'pigment':center,'options':{'opacity':.65}})
    return ops
