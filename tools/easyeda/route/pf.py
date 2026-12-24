"""배선기 입력 만들기 / 결과 합치기.  python3 route/pf.py in <out.txt> | python3 route/pf.py out <pf결과.json> <routes.json>"""
import json,math,sys,os,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import model,check; from zones import ZONES
B=model.B; m=.0254; K=[.0635,.1,.125,.15,.2]          # 폭 등급의 절반(mm)
R0=json.load(open(B+'route_pre.json')); M=model.build(); Q=check.shapes(M,R0)
par=list(range(len(Q)))
def fd(i):
    while par[i]!=i: par[i]=par[par[i]]; i=par[i]
    return i
by=collections.defaultdict(list)
for i,q in enumerate(Q):
    if q.net: by[q.net].append(i)
for g in by.values():
    for a in range(len(g)):
        for b in g[a+1:]:
            if Q[g[a]].L&Q[b].L and check.dist(Q[g[a]],Q[b])<=.001: par[fd(g[a])]=fd(b)
PL=[]                                                   # 플레인 구역: 넷, [바깥, 파낸 곳…]
for l,n,z in ZONES: PL.append((n,l,[z]+([w for L,k,w in ZONES if L==l and w is not z] if n=='+3V3' else [])))
def inzone(p,zz,mg=.3):
    if not check.inside(p,zz[0]) or any(check.inside(p,w) for w in zz[1:]): return False
    return min(check.sd(p,p,w[i-1],w[i]) for w in zz for i in range(len(w)))>mg
nets=sorted(by); nid={n:i for i,n in enumerate(nets)}
WD={'+3V3A':.2,'USB0_VBUS':.15,'DBG_VBUS':.25,'CAN?_H':.25,'CAN?_L':.25,'VDD_PHY0CAP':.2,'VDD_PHY1CAP':.2,'VDD_OTPCAP':.2,'VDD_PMCCAP':.2,'DBG_DP':.2,'DBG_DN':.2,'$2N106':.2}
EXTRA={'CN11.13','CN11.33','C26.2','R3.1','R2.1'}               # 패드 가운데로 잇는 짧은 선 때문에 간격이 모자랐던 패드
# 다른 넷의 비아를 두지 않는 곳: 내층 전원 길을 넓게 둔다 (넷, x0,y0,x1,y1)
KEEP=[('VDD_SOC',47.3,36.3,48.3,39.0),('VDD_SOC',47.5,34.7,48.2,35.5),('VDD_SOC',45.2,33.05,53.7,33.95),('VDD_SOC',51.3,27.1,53.4,28.95)]
# 면에 닿지 못하는 볼: 자기 비아 대신 같은 넷의 다른 패드로 잇는다
FORCE={('GND','U1.K5'),('+3V3','U1.K6')}
def klass(w): return max(k for k,h in enumerate(K) if h*2<=w+1e-6)
def units():
    U=[]
    for n in nets:
        g=collections.defaultdict(list)
        for i in by[n]: g[fd(i)].append(i)
        g=[v for v in g.values() if any(Q[i].k=='pad' for i in v)]; z=next((k for k,(a,_,_) in enumerate(PL) if a==n),None)
        if z is None:
            if len(g)>1: g.sort(key=lambda v:-len(v)); w=WD.get(n) or next((w for k,w in WD.items() if '?' in k and k.split('?')[0]==n[:3] and n.endswith(k.split('?')[1])),.127); U.append((n,klass(w),-1,g))
            continue
        on=[v for v in g if any((Q[i].k=='via' or Q[i].hole and Q[i].k=='pad') and inzone(Q[i].P[0],PL[z][2]) for i in v)]
        for v in list(g):
            f=next((Q[i].name for i in v if (n,Q[i].name) in FORCE),None)
            if f and v not in on: g.remove(v); U.append((n,klass(.15 if len(v)<3 else .2),-1,[v,[i for o in g for i in o]]))
        for v in g:
            if v in on: continue
            mn=min(min(q.bb[2]-q.bb[0],q.bb[3]-q.bb[1]) for q in (Q[i] for i in v) if q.k=='pad'); bga=any(Q[i].name.startswith('U1.') for i in v)
            U.append((n,klass(.2 if bga else min(.4,max(.127,mn*.8))),z,[v]+[o for o in on]))
    return U
def write(fn):
    U=units(); L=[]; A=L.append; r=lambda v:repr(round(v,5)); a1=next(q for q in Q if q.name=='U1.A1').P[0]; ox=a1[0]%.1; oy=a1[1]%.1
    A(f'90 68.58 {r(ox)} {r(oy)} {len(K)} '+' '.join(map(str,K))); A(str(len(Q)+len(KEEP)))
    for q in Q:
        ly=(1 if 1 in q.L else 0)|(2 if 2 in q.L else 0); ct=cv=.152; fl=1; net=nid[q.net] if q.net else -3
        if q.k=='npth': ct,cv,fl=.302,.352,2
        if q.k=='pad' and q.hole: fl=2; cv=max(.152,q.hole/2+.451+.1-.225-min(q.bb[2]-q.bb[0],q.bb[3]-q.bb[1])/2)
        if q.k=='pad' and q.name.startswith('MH'): ct,cv=.4,.4
        if q.k=='trk':
            fl=0; ct=cv=.102; x=min(p[0] for p in q.P)
            if q.net.startswith('PHY') and max(p[0] for p in q.P)<40.6 or q.net.startswith('USB0_D') and 12<x and max(p[0] for p in q.P)<56.2 and (q.P[0][1]>40 or q.P[1][1]>40): ct=.3; cv=.2
            if q.net[:4]=='XTAL' and x>52.7: ct=cv=.2
        if q.k=='via': fl=2; ct,cv=.102,.202
        e=.008 if q.name in EXTRA else .0003; ct+=e; cv+=e
        A(f"{net} {ly} {int(q.poly)} {fl} {r(q.r)} {ct} {r(cv)} {len(q.P)} "+' '.join(f'{r(x)} {r(y)}' for x,y in q.P))
    for n,x0,y0,x1,y1 in KEEP: A(f'{nid[n]} 0 1 0 0 0 -0.225 4 {x0} {y0} {x1} {y0} {x1} {y1} {x0} {y1}')
    A(str(len(PL)))
    for n,l,zz in PL:
        A(str(len(zz))); [A(f'{len(z)} '+' '.join(f'{r(x)} {r(y)}' for x,y in z)) for z in zz]
    ar=[(0,0,17.3,21.7,33.2,3),(0,0,35.5,21.7,51.4,3),(0,0,6,8.2,16,2),(0,0,52.5,8.2,62.5,2),(0,55.6,30,61,38.6,1.5),(1,55.6,30,61,38.6,.5)]
    A(str(len(ar))); [A(' '.join(map(str,a))) for a in ar]
    A(str(len(U)))
    for n,k,z,g in U: A(f'{nid[n]} {k} {z} {len(g)} '+' '.join(f'{len(v)} '+' '.join(map(str,v)) for v in g))
    open(fn,'w').write('\n'.join(L)+'\n'); json.dump(nets,open(B+'pf_nets.json','w')); return U
def merge(src,dst):
    d=json.load(open(src)); segs=list(R0['segs']); vias=list(R0['vias']); mil=lambda v:round(v/m,3); C={}
    for i,q in enumerate(Q):
        if q.k=='pad' and q.net: C.setdefault(q.net,[]).append(q)
    for ui,u in enumerate(d['units']):
        n=nets[u['net']]; w=K[u['k']]*2
        for s in u['seg']:
            l=[1,2][s[0]]; P=[tuple(p) for p in s[1:]]; out=[P[0]]
            for a,b,c in zip(P,P[1:],P[2:]):
                if abs((b[0]-a[0])*(c[1]-b[1])-(b[1]-a[1])*(c[0]-b[0]))>1e-6: out.append(b)
            out.append(P[-1])
            for e in(0,-1):          # 끝을 패드 가운데로 잇는다
                for q in C.get(n,[]):
                    if l in q.L and (check.inside(out[e],q.P) if q.poly else math.dist(out[e],q.P[0])<q.r):
                        c=(sum(p[0] for p in q.P)/len(q.P),sum(p[1] for p in q.P)/len(q.P))
                        if .01<math.dist(c,out[e])<.6: out.insert(0,c) if e==0 else out.append(c)
                        break
            segs+=[dict(net=n,layer=l,x1=mil(a[0]),y1=mil(-a[1]),x2=mil(b[0]),y2=mil(-b[1]),w=mil(w),u=ui) for a,b in zip(out,out[1:])]
        vias+=[dict(net=n,x=mil(x),y=mil(-y),d=17.717,h=7.874,u=ui) for x,y in u['via']]
    json.dump(dict(segs=segs,vias=vias),open(dst,'w'))
def warm(src,srcnets,dst):
    """이전 pf 결과를 지금 유닛 순서에 맞춰 옮긴다. 넷과 출발 패드로 짝을 찾는다"""
    d=json.load(open(src)); old=json.load(open(srcnets)); by=collections.defaultdict(list); L=[]; n0=0
    for u in d['units']:
        if u['ok'] and not u['bad']: by[old[u['net']]].append(u)
    hit=lambda p,q,l: l in q.L and (check.inside(p,q.P) if q.poly else math.dist(p,q.P[0])<=q.r+.08 if len(q.P)==1 else check.sd(p,p,q.P[0],q.P[-1])<=q.r+.08)
    U=units(); L.append(str(len(U)))
    for n,k,z,g in U:
        best=None
        for u in by[n]:
            if u['k']!=k: continue
            if z<0: best=u; break
            pts=[(s[0]+1,s[j]) for s in u['seg'] for j in(1,-1)]+[(l,v) for v in u['via'] for l in(1,2)]
            if any(hit(p,Q[i],l) for i in g[0] for l,p in pts): best=u; by[n].remove(u); break
        if best is None: L.append('0 0 0'); continue
        n0+=1; L.append(f"1 {len(best['seg'])} {len(best['via'])}")
        for s in best['seg']: L.append(f"{s[0]} {len(s)-1} "+' '.join(f'{x} {y}' for x,y in s[1:]))
        for x,y in best['via']: L.append(f'{x} {y}')
    open(dst,'w').write('\n'.join(L)+'\n'); print('짝 찾음',n0,'/',len(U))
if __name__=='__main__':
    if sys.argv[1]=='in':
        U=write(sys.argv[2]); print('유닛',len(U),'플레인 핀',sum(u[2]>=0 for u in U),'폭',collections.Counter(K[u[1]]*2 for u in U))
    elif sys.argv[1]=='warm': warm(*sys.argv[2:5])
    else: merge(*sys.argv[2:4])
