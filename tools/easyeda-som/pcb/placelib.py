# -*- coding: utf-8 -*-
"""layout.py(이 보드의 배치)가 쓰는 도구와 기본값. layout.py 첫 줄에 `from placelib import *`"""
import json,math,os,sys
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import board as K
B=K.B; W,H,EX,EY=K.W,K.HT,K.EX,K.EY
PARTS={p['ref']:p for p in json.load(open(B+'pcb_parts.json'))}   # pcb/import.js 또는 parts.js 가 만든다
pos,txt,box,lin={},[],[],[]
def P(r,x,y,rot=0): assert r in PARTS and r not in pos,r; pos[r]=(x,y,rot)          # 부품: 번호, x, y, 각도
def rows(x,y,dy,*items):                                                            # 세로로 같은 간격: (번호, 각도) ...
    for i,(r,rot) in enumerate(items): P(r,x,y+dy*i,rot)
LWS={1.0:.2,1.2:.2,1.5:.3,2.5:.4}                                                   # 글자 높이: 선 굵기
def tw(s,sz): return len(s)*sz*.98-.25*sz+LWS[sz]
def T(s,x,y,sz=1.0,rot=0,la=3,left=False): txt.append((s,x+(tw(s,sz)/2 if left else 0),y,sz,LWS[sz],rot,la))   # 실크 글자. la 3 위, 4 아래
HOLE_D,HOLE_PAD,HOLE_KEEP=K.HOLE['d'],K.HOLE['pad'],K.HOLE['keep']
HOLES=[(sx*(EX-K.HOLE['inset']),sy*(EY-K.HOLE['inset'])) for sy in(1,-1) for sx in(-1,1)]   # M3 서포트
# ---- layout.py 에서 바꾸는 것
EDGE=()        # 보드 끝을 넘어가도 되는 부품(커넥터)
KEEPOUT=[]     # 부품 금지: (이름, (x0,y0,x1,y1))
OUTLINES=[]    # 실크 네모 외곽선. 부품이 있는 곳에서만 끊는다: (x0,y0,x1,y1)
DASH=[]        # 세로 점선의 x. 부품과 글자를 피한다
LOGO=None      # 로고 (왼쪽 위 x, y, 길이). 그림은 logo.json
CHECKS=[]      # 이 보드에만 있는 검사: 함수(G) -> 문제 목록. G[부품] = (네모, 패드들). place.py 가 부른다
NEAR=''        # 핵심 거리(mm): 'U1.1 C1.1 1.8; ...'. 데이터시트의 "가깝게" 를 숫자로 적는다
def rotp(x,y,r):
    a=math.radians(r); c,s=round(math.cos(a)),round(math.sin(a)); return x*c-y*s,x*s+y*c
def geom(ref):
    p=PARTS[ref]; x,y,r=pos[ref]; r0=p['rot']; b=p['bb']; mm=.0254
    f=lambda px,py:(lambda q:(x+q[0],y+q[1]))(rotp((px-p['x'])*mm,(py-p['y'])*mm,r-r0))
    c=[f(b[a],b[d]) for a in('minX','maxX') for d in('minY','maxY')]
    bb=(min(q[0] for q in c),min(q[1] for q in c),max(q[0] for q in c),max(q[1] for q in c)); pads=[]
    for q in p['pads']:
        cx,cy=f(q['x'],q['y']); s=q['pad']
        if s[0]=='POLYGON': n=[v for v in s[1] if not isinstance(v,str)]; w,h=(max(n[0::2])-min(n[0::2]))*mm,(max(n[1::2])-min(n[1::2]))*mm; rr=r-r0
        else: w,h=s[1]*mm,s[2]*mm; rr=(q['r'] or 0)+r-r0
        if round(rr/90)%2: w,h=h,w
        pads.append((q['n'],cx,cy,w,h,q['net'],s[0]))
    return bb,pads
def tbb(t):
    s,x,y,sz,lw,r,_=t; w,h=tw(s,sz),sz+lw
    if r%180: w,h=h,w
    return x-w/2,y-h/2,x+w/2,y+h/2
def phys(ref,G):   # 실제로 닿는 크기: 패드 전체 + 풋프린트 이름의 몸체(L x W). 실크 외곽선은 뺀다
    import re
    bb,pads=G[ref]; q=[(x-w/2,y-h/2,x+w/2,y+h/2) for _,x,y,w,h,_,_ in pads]; m=re.search(r'_L([\d.]+)-W([\d.]+)',PARTS[ref].get('fp') or ''); x,y,r=pos[ref]
    if m:
        l,w=float(m[1]),float(m[2]); l,w=(w,l) if round(r/90)%2 else (l,w); q.append((x-l/2,y-w/2,x+l/2,y+w/2))
    elif ref[0] in 'JU': q.append(bb)   # 몸체 치수가 이름에 없으면 실크까지 본다
    return min(a[0] for a in q),min(a[1] for a in q),max(a[2] for a in q),max(a[3] for a in q)
ov=lambda a,b:(min(a[2],b[2])-max(a[0],b[0]),min(a[3],b[3])-max(a[1],b[1]))
def frame(o,i):   # 바깥 네모 o 와 안쪽 네모 i 사이의 띠 네 개(실드 프레임 자리)
    return [(o[0],o[1],o[2],i[1]),(o[0],i[3],o[2],o[3]),(o[0],o[1],i[0],o[3]),(i[2],o[1],o[2],o[3])]
