import sys; sys.path.insert(0,'.')
from gen import *
B={}
for n,x,y,w,h,net,sh in PADS:
    r=n.split('.')[0]
    if r=='TP': continue
    b=B.setdefault(r,[9e9,9e9,-9e9,-9e9]); b[0]=min(b[0],x-w/2);b[1]=min(b[1],y-h/2);b[2]=max(b[2],x+w/2);b[3]=max(b[3],y+h/2)
B['U1']=[41,28.29,53,40.29]; 
for j,(cx,cy,s) in J.items(): B[j]=[cx-8.76,cy-1.85,cx+8.76,cy+1.85]
L=list(B.items())
for i,(a,p) in enumerate(L):
    for b,q in L[i+1:]:
        g=max(q[0]-p[2],p[0]-q[2],q[1]-p[3],p[1]-q[3])
        if g<.22: print('가까움',a,b,round(g,2))
    for x,y in HOLES:
        g=math.hypot(max(p[0]-x,0,x-p[2]),max(p[1]-y,0,y-p[3]))-2.0
        if g<.2: print('구멍 가까움',a,round(g,2))
    e=min(p[0]-X0,p[1]-Y0,X1-p[2],Y1-p[3])
    if e<.35: print('외곽',a,round(e,2))
print('부품',len(L))
