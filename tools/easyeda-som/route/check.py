"""배선 검사: 간격, 끊김, 패드 중심. python3 route/check.py [routes.json]"""
import sys,os,json,math,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import rt,plan
R=json.load(open(sys.argv[1] if len(sys.argv)>1 else rt.B+'routes.json')); P=plan.P; segs,vias=R['segs'],R['vias']; TT,PT=.102,.12   # 선·비아끼리, 패드와 (PCB 규칙과 같다. JLC 최소 0.09, 0.10)
def sd(p,a,b):
    dx,dy=b[0]-a[0],b[1]-a[1]; L=dx*dx+dy*dy; k=max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/L)) if L else 0; return math.hypot(p[0]-a[0]-k*dx,p[1]-a[1]-k*dy)
def cross(a,b,c,d):
    o=lambda p,q,r:(q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0]); return o(a,b,c)*o(a,b,d)<0 and o(c,d,a)*o(c,d,b)<0
def ss(a,b,c,d): return 0 if cross(a,b,c,d) else min(sd(a,c,d),sd(b,c,d),sd(c,a,b),sd(d,a,b))
def rs(p,a,b,r=0):   # 직사각형 - 선분
    x0,y0,x1,y1=p; ins=lambda q:x0<=q[0]<=x1 and y0<=q[1]<=y1
    if ins(a) or ins(b): return 0
    c=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]; return min(ss(a,b,c[i],c[(i+1)%4]) for i in range(4))
def padd(p,a,b):
    if p.kind=='oval': h=min(p.hw,p.hh); u,v=p.hw-h,p.hh-h; return ss((p.x-u,p.y-v),(p.x+u,p.y+v),a,b)-h if u or v else sd((p.x,p.y),a,b)-h
    return rs((p.x-p.hw,p.y-p.hh,p.x+p.hw,p.y+p.hh),a,b)
O=[(s[0],{s[1]},(s[2],s[3]),(s[4],s[5]),s[6]/2,'선') for s in segs]+[(v[0],set(rt.K.CU),(v[1],v[2]),(v[1],v[2]),v[4]/2,'비아') for v in vias]
bad=[]; G=collections.defaultdict(list); C=1.0
for i,o in enumerate(O):
    for gx in range(int((min(o[2][0],o[3][0])-o[4]-.3)//C),int((max(o[2][0],o[3][0])+o[4]+.3)//C)+1):
        for gy in range(int((min(o[2][1],o[3][1])-o[4]-.3)//C),int((max(o[2][1],o[3][1])+o[4]+.3)//C)+1): G[gx,gy].append(i)
seen=set()
for c,L in G.items():
    for i in L:
        for j in L:
            if i<j and O[i][0]!=O[j][0] and O[i][1]&O[j][1] and (i,j) not in seen:
                seen.add((i,j)); a,b=O[i],O[j]; d=ss(a[2],a[3],b[2],b[3])-a[4]-b[4]
                if d<TT-1e-3: bad.append((round(d,3),a[5],a[0],b[5],b[0],[round(v,2) for v in a[2]],[round(v,2) for v in b[2]]))
con=collections.defaultdict(list)
for p in P:
    if p.ref=='MH':
        for o in O:
            d=sd((p.x,p.y),o[2],o[3])-o[4]
            if d<rt.K.HOLE['pad']/2+.199: bad.append((round(d,2),'M2 자리',o[0]))
        continue
    seen=set()
    for gx in range(int((p.x-p.hw)//C),int((p.x+p.hw)//C)+1):
        for gy in range(int((p.y-p.hh)//C),int((p.y+p.hh)//C)+1): seen.update(G.get((gx,gy),()))
    for i in seen:
        o=O[i]
        if not (o[1]&p.L): continue
        d=padd(p,o[2],o[3])-o[4]
        if o[0]!=p.net:
            # 도금 구멍은 구멍 벽에서 0.28 이상도 본다
            if d<(max(PT,.28-(p.hw-p.hole/2)) if p.hole else PT)-1e-3: bad.append((round(d,3),'패드',p.name,p.net,o[5],o[0],[round(v,2) for v in o[2]]))
        elif d<=-1e-3: con[p.net].append((p,i))
for x,y,r in plan.PEGS:
    for o in O:
        d=sd((x,y),o[2],o[3])-o[4]-r
        if d<.2-1e-3: bad.append((round(d,3),'고정 핀 구멍',o[0]))
HO=[(v[1],v[2],v[3]/2,.2) for v in vias]+[(p.x,p.y,p.hole/2,.45) for p in P if p.hole and p.ref!='MH']+[(x,y,r,.2) for x,y,r in plan.PEGS]
for i,a in enumerate(HO):
    for b in HO[:i]:
        if abs(a[0]-b[0])<3 and abs(a[1]-b[1])<3:
            d=math.hypot(a[0]-b[0],a[1]-b[1])-a[2]-b[2]
            if d<max(a[3],b[3])-1e-3: bad.append((round(d,3),'구멍-구멍',a[:2],b[:2]))
for r in plan.RING:
    for o in O:
        if o[0]!='GND' and 1 in o[1] and rs(r,o[2],o[3])-o[4]<.15-1e-3: bad.append((round(rs(r,o[2],o[3])-o[4],3),'실드 자리',o[0],[round(v,2) for v in o[2]]))
def inP(x,y,A):
    r=False
    for i in range(len(A)):
        (a,b),(c,d)=A[i-1],A[i]
        if (b>y)!=(d>y) and x<(c-a)*(y-b)/(d-b)+a: r=not r
    return r
for i,(n,z) in enumerate(plan.ZONES):   # L3 영역끼리 0.2 이상
    for m,y in plan.ZONES[:i]:
        d=min(ss(z[a-1],z[a],y[b-1],y[b]) for a in range(len(z)) for b in range(len(y)))
        if inP(*y[0],z) and d>.05: continue   # 큰 영역 안의 작은 영역(먼저 부은 것이 이긴다)
        if d<.199 or inP(*z[0],y) or inP(*y[0],z): bad.append((round(d,3),'L3 영역 겹침',n,m))
nets=collections.defaultdict(list); par={}
def F(i):
    while par[i]!=i: par[i]=par[par[i]]; i=par[i]
    return i
for i in range(len(O)): par[i]=i
for n in {p.net for p in P if p.net}: par['Z'+n]='Z'+n
for p in P: par[p.name,id(p)]=(p.name,id(p))
byn=collections.defaultdict(list)
for i,o in enumerate(O): byn[o[0]].append(i)
for n,L in byn.items():
    for a,i in enumerate(L):
        for j in L[:a]:
            if O[i][1]&O[j][1] and ss(O[i][2],O[i][3],O[j][2],O[j][3])-O[i][4]-O[j][4]<-1e-3: par[F(i)]=F(j)
for n,L in con.items():
    for p,i in L: par[F((p.name,id(p)))]=F(i)
Z=dict(plan.ZONES)
def zone(x,y): return next((n for n,z in plan.ZONES if inP(x,y,z)),None)
for i,o in enumerate(O):
    if o[5]=='비아' and (o[0]=='GND' or zone(*o[2])==o[0]): par[F(i)]=F('Z'+o[0])
for p in P:
    if p.net and p.hole and (p.net=='GND' or zone(p.x,p.y)==p.net): par[F((p.name,id(p)))]=F('Z'+p.net)   # 도금 구멍은 자기 면에 바로 닿는다
opens=[]
byp=collections.defaultdict(list)
for p in P:
    if p.net: byp[p.net].append(p)
for n,q in byp.items():
    g=collections.defaultdict(list)
    for p in q: g[F((p.name,id(p)))].append(p.name)
    if len(g)>1: g=sorted(g.values(),key=len); opens.append((n,[v[:6] for v in g[:-1]][:6]))
# 비아가 부품 패드에 걸치거나 바로 옆에 있는가. 같은 넷이라도 비아 테두리를 VP 이상 띄운다(커넥터 핀 J 는 0.03). DRC 와 loops.graze 는 이것을 보지 않는다
VP=.1; onpad=[]
for p in P:
    if p.ref in('MH','JP') or p.name in plan.THERMAL: continue
    for v in vias:
        if abs(v[1]-p.x)<p.hw+.4 and abs(v[2]-p.y)<p.hh+.4:
            d=padd(p,(v[1],v[2]),(v[1],v[2]))-v[4]/2
            if d<(.03 if p.ref[0]=='J' else VP)-2e-3: onpad.append((p.name,v[0],round(d,3),[round(v[1],2),round(v[2],2)]))
# 패드 중심: 패드 밖에서 들어온 선의 중심선이 패드의 가로 또는 세로 중심축 위에 있는가
off=[]; ent=0
for n,L in con.items():
    for p,i in L:
        o=O[i]
        if o[5]!='선' or p.name in plan.THERMAL: continue   # 바닥 패드는 넓은 면이라 중심을 따지지 않는다
        a,b=o[2],o[3]; ins=lambda q:abs(q[0]-p.x)<p.hw-1e-6 and abs(q[1]-p.y)<p.hh-1e-6
        if ins(a)==ins(b): continue
        ent+=1; dx,dy=b[0]-a[0],b[1]-a[1]
        e=abs(a[1]-p.y) if abs(dy)<1e-6 else abs(a[0]-p.x) if abs(dx)<1e-6 else abs((p.x-a[0])*dy-(p.y-a[1])*dx)/math.hypot(dx,dy)
        if e>.032: off.append((round(e,3),p.name,n,round(o[4]*2,2)))
# 핀보다 두꺼운 선: 패드 위를 지나는 선의 폭이 그 방향의 패드 폭보다 넓은가
fat=set()
for n,l,x1,y1,x2,y2,w in R['segs']:
    h=abs(y1-y2)<1e-3; v=abs(x1-x2)<1e-3
    if h==v: continue
    for p in byp.get(n,[]):
        if l in p.L and p.ref!='MH' and rs((p.x-p.hw,p.y-p.hh,p.x+p.hw,p.y+p.hh),(x1,y1),(x2,y2))==0 and w>2*(p.hh if h else p.hw)+.01: fat.add((p.name,n,round(w,2),round(2*(p.hh if h else p.hw),2)))
# IC 핀에 긴 방향으로만 드나드는가, 자기 핀의 가장자리를 타거나 핀 바로 앞에서 꺾지 않는가. 방열 패드 비아가 패드 몸통 안에 있는가
side=set()
for n,l,x1,y1,x2,y2,w in R['segs']:
    h=abs(y1-y2)<1e-3; v=abs(x1-x2)<1e-3
    if h==v: continue
    for p in byp.get(n,[]):
        A=rt.pin_axis(p)
        if not A or l not in p.L: continue
        c,k,o,oc,ok=(y1-p.y,p.hh,sorted((x1,x2)),p.x,p.hw) if h else (x1-p.x,p.hw,sorted((y1,y2)),p.y,p.hh)
        if abs(c)<k+w/2-.005 and min(o[1],oc+ok)-max(o[0],oc-ok)>.02 and (A!=(1 if h else 2) or abs(c)>.032): side.add((p.name,n,round(w,2)))
EP=plan.THERMAL   # 방열 패드 몸통(가, 세)
epv=[]
for p in P:
    if p.name in EP:
        a,b=EP[p.name]
        for n,x,y,h_,d in R['vias']:
            if n==p.net and abs(x-p.x)<p.hw+d/2 and abs(y-p.y)<p.hh+d/2 and (abs(x-p.x)+d/2>a/2+.005 or abs(y-p.y)+d/2>b/2+.005): epv.append((p.name,round(x-p.x,2),round(y-p.y,2)))
# 직각 모서리(패드·비아·갈림길 밖)와, 양 끝이 직각인 짧은 계단
import collections as _c
_S=[z for z in R['segs'] if math.hypot(z[2]-z[4],z[3]-z[5])>1e-3]; _E=_c.defaultdict(list); _V={(v[0],round(v[1],2),round(v[2],2)) for v in R['vias']}
for i,z in enumerate(_S):
    for a in(2,4): _E[z[0],z[1],round(z[a],2),round(z[a+1],2)].append((i,a))
def _u(i,a): z=_S[i]; x,y=z[6-a]-z[a],z[7-a]-z[a+1]; m=math.hypot(x,y); return x/m,y/m
rc={}; step=[]
for k,L in _E.items():
    if len(L)!=2 or any(v[0]==k[0] and math.hypot(v[1]-k[2],v[2]-k[3])<v[4]/2+.02 for v in R['vias']) or any(k[1] in p.L and abs(k[2]-p.x)<=p.hw and abs(k[3]-p.y)<=p.hh for p in byp.get(k[0],[])): continue
    u,v=_u(*L[0]),_u(*L[1])
    if abs(u[0]*v[0]+u[1]*v[1])<.02 and not any(j not in(L[0][0],L[1][0]) and z[0]==k[0] and z[1]==k[1] and sd((k[2],k[3]),(z[2],z[3]),(z[4],z[5]))<6e-3 for j,z in enumerate(_S)): rc[k]=min(math.hypot(_S[i][2]-_S[i][4],_S[i][3]-_S[i][5]) for i,_ in L)
for z in _S:
    d=math.hypot(z[2]-z[4],z[3]-z[5])
    if d<.35 and all((z[0],z[1],round(z[a],2),round(z[a+1],2)) in rc for a in(2,4)): step.append((z[0],z[1],round(z[2],2),round(z[3],2),'길이',round(d,2)))
# 핀마다 넷이 회로도(build/netlist.json)와 같은가. PCB 에서 넷이 지워지거나 바뀌면 간격 검사와 DRC 로는 안 잡힌다. 이름이 $ 로 시작하는 넷은 묶음으로 비교한다
_N={q:n for n,L in json.load(open(rt.B+'netlist.json')).items() for q in L if len(L)>1}; _g=_c.defaultdict(set)
for p in P:
    if p.ref not in('MH','JP'): _g[p.net or ''].add(p.name)
_w=_c.defaultdict(set)
for q,n in _N.items(): _w[n].add(q)
netbad=[]
for p in P:
    if p.ref in('MH','JP'): continue
    n=_N.get(p.name)
    if n is None: ok=not p.net or len(_g[p.net])==1
    elif n.startswith('$'): ok=bool(p.net) and _g[p.net]==_w[n]
    else: ok=p.net==n
    if not ok: netbad.append((p.name,'회로도',n or '(없음)','PCB',p.net or '(비었음)'))
if __name__=='__main__':
    print('간격 위반',len(bad)); [print('  ',*b) for b in sorted(bad,key=str)[:40]]
    print('끊긴 넷',len(opens)); [print('  ',*b) for b in opens[:40]]
    print('패드에 걸치거나 붙은 비아',len(onpad)); [print('  ',*b) for b in sorted(onpad,key=lambda t:t[2])[:40]]
    print('패드 진입',ent,'중심 벗어남(0.03 초과)',len(off)); [print('  ',*b) for b in sorted(off,reverse=True)[:40]]
    print('핀보다 두꺼운 선',len(fat)); [print('  ',*b) for b in sorted(fat)]
    print('핀 옆구리·가장자리',len(side)); [print('  ',*b) for b in sorted(side)]
    print('패드 몸통을 벗어난 방열 비아',len(epv)); [print('  ',*b) for b in sorted(epv)]
    print('짧은 직각 계단',len(step),'직각 모서리',len(rc)); [print('  ',*b) for b in sorted(step)]
    print('회로도와 넷이 다른 핀',len(netbad)); [print('  ',*b) for b in sorted(set(netbad))[:40]]
    import loops
    PP=[p for p in P if p.ref!='MH']; w=loops.power(); q=[(n,i[0]) if i else (n,) for n,*i in loops.find(R,PP) if n not in w]; print('갈라졌다 다시 붙는 신호선',len(q)); [print('  ',b[0]) for b in q]
    q=loops.graze(R,PP); print('이어지지 않고 스치기만 하는 같은 넷',len(q)); [print('  ',*b) for b in q[:40]]
    q=[g for g in plan.GUARD if loops.bypass(segs,vias,PP,*g)]; print('보호 소자를 거치지 않는 길',len(q),'/',len(plan.GUARD)); [print('  ',b[0]) for b in q]
    for f in plan.CHECKS: q=f(R['segs'],R['vias'],P); print('보드 전용',f.__name__,len(q)); [print('  ',*b) for b in q[:40]]
