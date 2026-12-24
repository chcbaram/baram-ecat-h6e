"""배선 그림. python3 route/draw.py <routes.json> <out.png> [x0 y0 x1 y1] [배율] — 탑 빨강, 바텀 파랑, 비아 회색"""
import sys,json,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import model,check; from zones import ZONES
from PIL import Image,ImageDraw
a=sys.argv; R=json.load(open(a[1])); bx=[float(v) for v in a[3:7]] if len(a)>6 else [0,0,90,68.58]; k=float(a[7]) if len(a)>7 else 20
Q=check.shapes(model.build(),R); im=Image.new('RGB',(int((bx[2]-bx[0])*k),int((bx[3]-bx[1])*k)),(12,12,14)); f=lambda p:((p[0]-bx[0])*k,(p[1]-bx[1])*k)
def layer(l,col,tcol):
    global im
    o=Image.new('RGB',im.size,(0,0,0)); d=ImageDraw.Draw(o)
    for q in Q:
        if l not in q.L or q.k=='via' or q.k=='npth': continue
        c=col if q.k=='pad' else tcol; P=[f(p) for p in q.P]; w=q.r*k
        if q.poly: d.polygon(P,fill=c)
        else:
            if len(P)>1: d.line(P,fill=c,width=max(1,int(w*2)))
            for x,y in P: d.ellipse((x-w,y-w,x+w,y+w),fill=c)
    from PIL import ImageChops; im=ImageChops.add(im,o)
layer(2,(0,40,110),(40,90,255)); layer(1,(150,30,20),(230,60,40)); d=ImageDraw.Draw(im)
for l,n,z in ZONES[2:]: d.line([f(p) for p in z+[z[0]]],fill=(240,200,40) if n=='+5V' else (60,220,120),width=1)
for q in Q:
    if q.k in('via','npth'): x,y=f(q.P[0]); w=q.r*k; d.ellipse((x-w,y-w,x+w,y+w),fill=(170,170,170) if q.k=='via' else (70,70,70)); w=q.hole/2*k; d.ellipse((x-w,y-w,x+w,y+w),fill=(0,0,0))
im.save(a[2])
