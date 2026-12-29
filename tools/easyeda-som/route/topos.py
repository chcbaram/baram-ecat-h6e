"""gen.py 의 배치를 SoM PCB 좌표(원점 보드 중심, 위 +y)와 각도로 바꾼다. 실제 풋프린트 패드와 맞는 각도를 찾는다"""
import json,math
from gen import *
R=T_+'/easyeda-som/'; P={p['ref']:p for p in json.load(open(R+'build/pcb_parts.json'))}; mx,my=(X0+X1)/2,(Y0+Y1)/2
W={}
for n,x,y,w,h,net,sh in PADS:
    r,k=n.split('.')
    if r[0]!='J' and r!='TP': W.setdefault(r,[]).append((k,x-mx,my-y,net))
out={}
for r,p in P.items():
    if r[0]=='J': out[r]=(round(J[r][0]-mx,3),round(my-J[r][1],3),0,0); continue
    best=None
    for rot in(0,90,180,270):
        a=math.radians(rot); c,s=round(math.cos(a)),round(math.sin(a)); q=[((e['x']-p['x'])*.0254,(e['y']-p['y'])*.0254,e['net'] or '') for e in p['pads']]
        q=[(x*c-y*s,x*s+y*c,n) for x,y,n in q]; ox=sum(v[1] for v in W[r])/len(W[r])-sum(v[0] for v in q)/len(q); oy=sum(v[2] for v in W[r])/len(W[r])-sum(v[1] for v in q)/len(q)
        nm=lambda n:'$' if n.startswith('$') else n
        d=max(min(math.hypot(x+ox-u[1],y+oy-u[2])+(9 if nm(n)!=nm(u[3]) else 0) for u in W[r]) for x,y,n in q)
        if best is None or d<best[3]-1e-6: best=(round(ox,3),round(oy,3),rot,round(d,3))
    out[r]=best
print('맞지 않는 부품',{r:v for r,v in out.items() if v[3]>.06}); json.dump(out,open(R+'build/topos.json','w')); print(out)
