# -*- coding: utf-8 -*-
"""result/route.json + pins.json(배선 시험 결과) -> build/routes.json (PCB 좌표 mm, 보드 중심 원점, 위가 +y). 층: 1 L1, 17 L4, 2 L6. python3 route/topcb.py"""
import sys,os,json,math,importlib.util
H=os.path.dirname(os.path.abspath(__file__))+'/'; sys.path.insert(0,H)
sp=importlib.util.spec_from_file_location('somrun',H+'run.py'); M=importlib.util.module_from_spec(sp); sp.loader.exec_module(M)
P,T,V,d=M.merge(H+'result/route.json',H+'result/pins.json'); OX,OY=43.8,34.29; LY={1:1,2:2,10:1,11:17,12:2}
import rt; _r={p.name:p.net for p in rt.load()}; NM={p[5]:_r[p[0]] for p in P if p[5].startswith('$')}   # 이름 없는 넷은 프로젝트마다 번호가 달라 핀으로 찾는다
T=[(NM.get(n,n),*q) for n,*q in T]; V=[(NM.get(n,n),*q) for n,*q in V]
f=lambda p:(round(p[0]-OX,4),round(OY-p[1],4)); segs=[]; seen=set()
for n,l,w,q in T:
    for a,b in zip(q,q[1:]):
        a,b=f(a),f(b); k=(n,l,*sorted((a,b)),w)
        if math.dist(a,b)>1e-3 and k not in seen: seen.add(k); segs.append([n,LY[l],*a,*b,round(w,4)])
vias=[[n,*f((x,y)),.2,.45] for n,x,y in V]
MOVE=[('GND',-8.099,-14.201,-8.3,-14.201)]   # 커넥터 고정 패드에 붙은 비아를 선을 따라 옮긴다: 넷, 원래 자리, 새 자리
for n,x,y,a,b in MOVE:
    hit=0
    for v in vias:
        if v[0]==n and math.dist(v[1:3],(x,y))<.02: v[1:3]=[a,b]; hit+=1
    for s in segs:
        for i in(2,4):
            if s[0]==n and math.dist(s[i:i+2],(x,y))<.02: s[i:i+2]=[a,b]
    print('옮긴 비아',n,(a,b),hit)
def octi(a,b):   # 45도 배수 두 토막 이하로 잇기
    dx,dy=b[0]-a[0],b[1]-a[1]; d=min(abs(dx),abs(dy))
    if d<2e-3 or abs(abs(dx)-abs(dy))<2e-3: return [a,b]
    return [a,(a[0]+math.copysign(d,dx),a[1]+math.copysign(d,dy)),b]
def dps(p,a,b): dx,dy=b[0]-a[0],b[1]-a[1]; L=dx*dx+dy*dy; k=0 if L==0 else max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/L)); return math.hypot(p[0]-a[0]-k*dx,p[1]-a[1]-k*dy)
import collections
N=collections.defaultdict(list)
for q in segs: N[q[0],q[1]].append(q)
add=0
for v in vias:   # 비아 테두리에만 닿은 선은 끝을 비아 중심까지 잇는다
    c=tuple(v[1:3])
    for l in(1,17,2):
        L=N.get((v[0],l),[])
        near=[q for q in L if dps(c,q[2:4],q[4:6])<v[4]/2]
        if not near or any(dps(c,q[2:4],q[4:6])<.006 for q in near): continue
        w,e=min(((q[6],tuple(q[i:i+2])) for q in near for i in(2,4)),key=lambda t:math.dist(t[1],c))
        if math.dist(e,c)>.35: continue
        p=octi(e,c)
        for a,b in zip(p,p[1:]): q=[v[0],l,*[round(t,4) for t in(*a,*b)],w]; segs.append(q); N[v[0],l].append(q); add+=1
def joined(L):   # 한 줄로 이어진 토막 합치기. 셋 이상 만나는 점과 비아는 남긴다
    K=lambda p:(round(p[0],3),round(p[1],3)); on={K(v[1:3]) for v in vias}; ch=True
    while ch:
        ch=False; E=collections.defaultdict(list)
        for q in L: E[K(q[2:4])].append(q); E[K(q[4:6])].append(q)
        dead=set()
        for k,g in E.items():
            if len(g)!=2 or k in on or g[0] is g[1] or g[0][6]!=g[1][6] or id(g[0]) in dead or id(g[1]) in dead: continue
            o=[q[4:6] if K(q[2:4])==k else q[2:4] for q in g]; u=(o[0][0]-k[0],o[0][1]-k[1]); w=(o[1][0]-k[0],o[1][1]-k[1]); m=math.hypot(*u)*math.hypot(*w)
            if m<1e-9 or abs(u[0]*w[1]-u[1]*w[0])/m>.004 or u[0]*w[0]+u[1]*w[1]>0: continue
            dead|={id(g[0]),id(g[1])}; L.append([*g[0][:2],*o[0],*o[1],g[0][6]]); ch=True
        L=[q for q in L if id(q) not in dead]
    return L
n0=len(segs); segs=[q for g in N.values() for q in joined(g)]; print('비아 중심까지 이은 토막',add,'합치기',n0,'->',len(segs))
B=os.path.dirname(H[:-1])+'/build/'; json.dump(dict(segs=segs,vias=vias,bad=[]),open(B+'routes.json','w')); print('선',len(segs),'비아',len(vias),{l:sum(s[1]==l for s in segs) for l in(1,17,2)})
