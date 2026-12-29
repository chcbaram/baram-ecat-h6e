"""확대 그림: python3 route/view.py <배선.json|-> <out.png> x0 y0 x1 y1 [배율] [층 1|2|15|16|0]   (mm, 보드 중심 원점)"""
import sys,json,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import rt
from PIL import Image,ImageDraw,ImageFont,ImageChops
a=sys.argv; R=json.load(open(a[1])) if a[1]!='-' else dict(segs=[],vias=[]); x0,y0,x1,y1=map(float,a[3:7]); k=float(a[7]) if len(a)>7 else 40; only=int(a[8]) if len(a)>8 else 0
W,H=int((x1-x0)*k),int((y1-y0)*k); f=lambda x,y:((x-x0)*k,(y1-y)*k); im=Image.new('RGB',(W,H),(10,12,16)); F=lambda s:rt.K.font(s)
C={1:(225,60,45),2:(50,100,255),16:(230,170,40),15:(60,160,80)}
try:
    import plan
    if only in(0,16):
        d=ImageDraw.Draw(im)
        for n,z in plan.ZONES: d.polygon([f(*p) for p in z],fill=(48,38,14) if only==0 else (110,85,30),outline=(200,150,40)); x,y=f(sum(p[0] for p in z)/len(z),sum(p[1] for p in z)/len(z)); d.text((x-15,y),n,font=F(int(k*.6)),fill=(230,190,90))
except ImportError: pass
def layer(l):
    global im
    o=Image.new('RGB',(W,H)); d=ImageDraw.Draw(o)
    for p in rt.load():
        if l in p.L: q=[*f(p.x-p.hw,p.y+p.hh),*f(p.x+p.hw,p.y-p.hh)]; c=tuple(int(v*.55) for v in C[l]) if p.net!='GND' else (25,85,45); d.rounded_rectangle(q,radius=0 if p.kind=='rect' else min(p.hw,p.hh)*k,fill=c)
    for s in R['segs']:
        if s[1]==l: w=max(1,int(s[6]*k)); A,Bq=f(s[2],s[3]),f(s[4],s[5]); d.line([A,Bq],fill=C[l],width=w); [d.ellipse((x-w/2,y-w/2,x+w/2,y+w/2),fill=C[l]) for x,y in(A,Bq)]
    im=ImageChops.lighter(im,o)
for l in(2,1) if not only else (only,):
    if l in(1,2): layer(l)
d=ImageDraw.Draw(im)
for v in R['vias']: x,y=f(v[1],v[2]); r=v[4]/2*k; d.ellipse((x-r,y-r,x+r,y+r),fill=(170,170,170) if v[0]!='GND' else (90,150,110)); r=v[3]/2*k; d.ellipse((x-r,y-r,x+r,y+r),fill=(0,0,0))
if k>=30:
    for p in rt.load():
        if x0<p.x<x1 and y0<p.y<y1: x,y=f(p.x,p.y); s=p.num if p.ref[0] in'UXQK' or p.ref.startswith('CN') else p.ref+'.'+p.num; g=F(max(9,int(k*.2))); d.text((x,y-6),s,font=g,fill=(255,255,255),anchor='mm'); d.text((x,y+6),p.net[:10],font=F(max(8,int(k*.16))),fill=(255,230,120),anchor='mm')
g=F(12)
for i in range(int(x0),int(x1)+1): x,_=f(i,0); d.line((x,0,x,5),fill=(120,120,120)); d.text((x+2,2),str(i),font=g,fill=(150,150,150))
for i in range(int(y0),int(y1)+1): _,y=f(0,i); d.line((0,y,5,y),fill=(120,120,120)); d.text((6,y-7),str(i),font=g,fill=(150,150,150))
im.save(a[2])
