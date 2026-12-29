import sys; sys.path.insert(0,'.')
from gen import *
from PIL import Image,ImageDraw,ImageFont
S=34; im=Image.new('RGB',(int(35*S),int(30*S)),(14,16,20)); d=ImageDraw.Draw(im); f=lambda x,y:((x-X0)*S,(y-Y0)*S)
try: F=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',15)
except Exception: F=None
def R(x,y,w,h,**k): d.rectangle([*f(x-w/2,y-h/2),*f(x+w/2,y+h/2)],**k)
R((X0+X1)/2,(Y0+Y1)/2,34.95,29.95,outline=(200,0,200))
R(47,34.29,12,12,outline=(220,180,40)); 
for j,(cx,cy,s) in J.items(): R(cx,cy,17.52,3.38,outline=(220,180,40)); d.text(f(cx-.4,cy-.2),j,fill=(220,180,40),font=F)
for x,y in HOLES: d.ellipse([*f(x-2,y-2),*f(x+2,y+2)],outline=(150,150,150)); d.ellipse([*f(x-1.1,y-1.1),*f(x+1.1,y+1.1)],fill=(90,90,90))
c={}
for n,x,y,w,h,net,sh in build(0)[0]:
    R(x,y,w,h,fill=(60,110,60) if net=='GND' else (190,60,50) if net in('+3V3','VDD_SOC','+3V3A') else (60,100,190)); c.setdefault(n.split('.')[0],[]).append((x,y))
for r,p in c.items():
    if r[0] in 'J' or r=='U1': continue
    x=sum(a for a,_ in p)/len(p); y=sum(b for _,b in p)/len(p); d.text((f(x,y)[0]-12,f(x,y)[1]-8),r,fill=(255,255,255),font=F)
im.save(sys.argv[1]); 
for r in STR: print(r,[(q[0],q[5]) for q in raw(r)],end=' ')
print()
for r in('U11','U10','L2','X1','C29','C30','R15','R21'):
    b=[p for p in PADS if p[0].startswith(r+'.')]; print(r,[round(v,2) for v in(min(p[1]-p[3]/2 for p in b),min(p[2]-p[4]/2 for p in b),max(p[1]+p[3]/2 for p in b),max(p[2]+p[4]/2 for p in b))])
