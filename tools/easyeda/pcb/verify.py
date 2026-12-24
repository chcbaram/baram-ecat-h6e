"""EasyEDA 에서 다시 읽은 좌표(build/pcb_real.json) <-> place.py <-> 설계 넷리스트 대조"""
import json,collections
from place import *
Q=json.load(open(B+'pcb_real.json')); bad=0; mil=lambda v:v/.0254
assert set(Q)==set(pos)
for r,q in Q.items():
    if q['lock']: print('잠김',r)
    x,y,ro=pos[r]; ox,oy=out(x,y)
    if abs(q['x']-ox)>.5 or abs(q['y']-oy)>.5 or round(q['rot']-ro-ROT)%360: bad+=1; print('위치 다름',r,q['x'],q['y'],q['rot'])
    want=collections.Counter((n,round(out(cx,cy)[0]/3),round(out(cx,cy)[1]/3)) for n,cx,cy,*_ in geom(r)[1])
    for n,px,py,net in q['pads']:
        if not any(w[0]==n and abs(w[1]*3-px)<6 and abs(w[2]*3-py)<6 for w in want): bad+=1; print('패드 다름',r,n)
E=collections.defaultdict(set)
for r,q in Q.items():
    for n,_,_,net in q['pads']:
        if net: E[net].add(r+'.'+n)
D={frozenset(v) for v in json.load(open(B+'netlist.json')).values() if len(v)>1}
S={frozenset(v) for v in E.values() if len(v)>1}
print('부품',len(Q),'위치·패드 불일치',bad,'| 넷',len(S),'설계와 차이',len(S^D))
