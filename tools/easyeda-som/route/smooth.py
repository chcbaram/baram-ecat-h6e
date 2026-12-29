# -*- coding: utf-8 -*-
"""선 다듬기: build/routes.json 을 읽어 비아는 그대로 두고 선만 편다. 잔 계단과 되꺾임을 없애고 패드 중심으로 들어가게 한다. 결과는 같은 파일.
이더넷·USB 페어, 크리스털, VDD_SOC, 코일, +3V3A 는 손 배선이라 건드리지 않는다. python3 route/smooth.py"""
import sys,os,json,math,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); sys.argv=sys.argv[:1]
import numpy as np, rt, plan, loops
R=json.load(open(rt.B+'routes.json')); P=[p for p in plan.P if p.ref!='MH']; S2=2**.5
KEEP=lambda n:n[:4]=='XTAL' or n in('VDD_SOC','+3V3A') or n.startswith('$') or (n[:3]=='PHY' and n[-2:] in('_P','_N')) or n[:6]=='USB0_D'
PAIR=lambda n:(n[:3]=='PHY' and n[-2:] in('_P','_N')) or n[:6]=='USB0_D' or n[:4]=='XTAL'
# 장애물: 층마다 [x1,y1,x2,y2,반폭+간격], 넷
def pobs(p):
    if p.kind=='oval': h=min(p.hw,p.hh); u,v=p.hw-h,p.hh-h; return [(p.x-u,p.y-v,p.x+u,p.y+v,h+.122)]
    c=[(p.x-p.hw,p.y-p.hh),(p.x+p.hw,p.y-p.hh),(p.x+p.hw,p.y+p.hh),(p.x-p.hw,p.y+p.hh)]; return [(*c[i-1],*c[i],.122) for i in range(4)]
FX=collections.defaultdict(list)
for p in P:
    for l in p.L: FX[l]+=[(*o,p.net) for o in pobs(p)]
for v in R['vias']:
    for l in(1,17,2): FX[l].append((v[1],v[2],v[1],v[2],v[4]/2+.103,v[0]))
for p in plan.P:
    if p.ref=='MH':
        for l in(1,17,2): FX[l].append((p.x,p.y,p.x,p.y,rt.K.HOLE['pad']/2+.2,''))
seg=[s for s in R['segs']]
def table(l,skip=None):
    q=FX[l]+[(*s[2:6],s[6]/2+(.2 if PAIR(s[0]) and s[1]==1 else .103),s[0]) for s in SG if s[1]==l and s is not skip]; return np.array([o[:5] for o in q]),np.array([o[5] for o in q])
def pd(px,py,A):
    dx,dy=A[:,2]-A[:,0],A[:,3]-A[:,1]; L=dx*dx+dy*dy; L[L==0]=1; t=np.clip(((px-A[:,0])*dx+(py-A[:,1])*dy)/L,0,1); return np.hypot(px-A[:,0]-t*dx,py-A[:,1]-t*dy)
def clear(a,b,A,h):
    if max(abs(a[0]),abs(b[0]))+h>rt.W2-.3 or max(abs(a[1]),abs(b[1]))+h>rt.H2-.3: return False
    m=.9+h; k=(np.minimum(A[:,0],A[:,2])<max(a[0],b[0])+m)&(np.maximum(A[:,0],A[:,2])>min(a[0],b[0])-m)&(np.minimum(A[:,1],A[:,3])<max(a[1],b[1])+m)&(np.maximum(A[:,1],A[:,3])>min(a[1],b[1])-m); Q=A[k]
    if not len(Q): return True
    r=Q[:,4]+h
    if (pd(*a,Q)<r).any() or (pd(*b,Q)<r).any(): return False
    s=np.array([[*a,*b]]); d1=np.array([pd(x,y,s)[0] for x,y in Q[:,:2]]); d2=np.array([pd(x,y,s)[0] for x,y in Q[:,2:4]])
    if (d1<r).any() or (d2<r).any(): return False
    o=lambda px,py,qx,qy,rx,ry:(qx-px)*(ry-py)-(qy-py)*(rx-px)
    return not ((o(*a,*b,Q[:,0],Q[:,1])*o(*a,*b,Q[:,2],Q[:,3])<0)&(o(Q[:,0],Q[:,1],Q[:,2],Q[:,3],*a)*o(Q[:,0],Q[:,1],Q[:,2],Q[:,3],*b)<0)).any()
def octi(a,b):   # a 에서 b 까지 45도 두 토막: 비스듬히 먼저, 곧게 먼저
    dx,dy=b[0]-a[0],b[1]-a[1]; ax,ay=abs(dx),abs(dy); d=min(ax,ay)
    if d<2e-3 or abs(ax-ay)<2e-3: return [[a,b]]
    sx,sy=math.copysign(d,dx),math.copysign(d,dy); return [[a,(a[0]+sx,a[1]+sy),b],[a,(b[0]-sx,b[1]-sy),b]]
def u(a,b): L=math.dist(a,b); return ((b[0]-a[0])/L,(b[1]-a[1])/L)
def turn(p,q): c=p[0]*q[0]+p[1]*q[1]; return 0 if c>.99 else .06 if c>.6 else .5 if c>-.1 else 3
def off(p,path,atend):   # 패드로 들어오는 토막의 중심선이 패드 중심에서 벗어난 거리
    q=path[::-1] if atend else path
    for a,b in zip(q,q[1:]):
        if not(abs(b[0]-p.x)<p.hw and abs(b[1]-p.y)<p.hh):
            L=math.dist(a,b); return abs((p.x-a[0])*(b[1]-a[1])-(p.y-a[1])*(b[0]-a[0]))/L if L>1e-6 else 0
    return 0
def side(p,path,atend):   # 긴 핀은 긴 방향으로만 드나든다
    if p is None or max(p.hw,p.hh)<1.6*min(p.hw,p.hh) or p.ref[0] not in 'JU': return 0
    q=path[::-1] if atend else path
    for a,b in zip(q,q[1:]):
        if not(abs(b[0]-p.x)<p.hw and abs(b[1]-p.y)<p.hh): d=u(a,b); return 0 if abs(d[0] if p.hw>p.hh else d[1])>.99 else .6
    return 0
def simp(q):
    o=[q[0]]
    for i in range(1,len(q)-1):
        if math.dist(o[-1],q[i])<1e-3: continue
        if math.dist(q[i],q[i+1])>1e-3 and turn(u(o[-1],q[i]),u(q[i],q[i+1]))==0 and abs((q[i][0]-o[-1][0])*(q[i+1][1]-o[-1][1])-(q[i][1]-o[-1][1])*(q[i+1][0]-o[-1][0]))<2e-3*math.dist(o[-1],q[i+1]): continue
        o.append(q[i])
    return o+[q[-1]] if math.dist(o[-1],q[-1])>1e-3 or len(o)==1 else o[:-1]+[q[-1]]
def cost(q,pa,pb):
    q=simp(q); L=sum(math.dist(a,b) for a,b in zip(q,q[1:])); t=sum(turn(u(a,b),u(b,c)) for a,b,c in zip(q,q[1:],q[2:]))
    return L+t+sum((1.5 if off(p,q,e)>.03 else 0)+side(p,q,e) for p,e in((pa,False),(pb,True)) if p)
def improve(q,w,A,pa,pb,W=16,st=.2):
    h=w/2; c0=cost(q,pa,pb); pts=[q[0]]; ld=[0]
    if pa: pts.append((pa.x,pa.y))
    for a,b in zip(q,q[1:]):
        k=max(1,round(math.dist(a,b)/st)); pts+=[(a[0]+(b[0]-a[0])*i/k,a[1]+(b[1]-a[1])*i/k) for i in range(1,k+1)]
    if pb: pts.append((pb.x,pb.y))
    s0=1 if pa else 0; n=len(pts); C=[9e9]*n; pr=[None]*n; C[s0]=0; dr=[None]*n
    for i in range(s0,n-1):
        if C[i]>8e9: continue
        for j in range(i+1,min(n,i+W+1)) if i+W<n else range(i+1,n):
            if math.dist(pts[i],pts[j])<1e-3:
                if C[i]<C[j]: C[j]=C[i]; pr[j]=(i,[pts[i],pts[j]]); dr[j]=dr[i]
                continue
            for e in octi(pts[i],pts[j]):
                d=[u(a,b) for a,b in zip(e,e[1:])]; c=C[i]+sum(math.dist(a,b) for a,b in zip(e,e[1:]))+(turn(*d) if len(d)>1 else 0)+(turn(dr[i],d[0]) if dr[i] else 0)+.01
                if i==s0 and pa: c+=(1.5 if off(pa,e,False)>.03 and not(abs(e[-1][0]-pa.x)<pa.hw and abs(e[-1][1]-pa.y)<pa.hh) else 0)+side(pa,e,False)
                if j==n-1 and pb: c+=(1.5 if off(pb,e,True)>.03 and not(abs(e[0][0]-pb.x)<pb.hw and abs(e[0][1]-pb.y)<pb.hh) else 0)+side(pb,e,True)
                if c<C[j]-1e-6 and all(clear(a,b,A,h) for a,b in zip(e,e[1:])): C[j]=c; pr[j]=(i,e); dr[j]=d[-1]
    if C[-1]>8e9: return None
    o=[]; j=n-1
    while j!=s0: i,e=pr[j]; o=e[:-1]+o; j=i
    o=simp(o+[pts[-1]]); return o if cost(o,pa,pb)<c0-.02 else None
SG=[]; 
N=collections.defaultdict(list)
for s in seg: N[s[0]].append(s)
CH=[]
for n,L in N.items():
    if KEEP(n): SG+=L; continue
    vs=[(v[1],v[2]) for v in R['vias'] if v[0]==n]; pads=[p for p in P if p.net==n]; K=lambda q:(round(q[0],2),round(q[1],2)); G=collections.defaultdict(list); E=[]
    for l,a,b,i in loops.pieces(L,vs):
        E.append((l,a,b,L[i][6])); G[l,K(a)].append(len(E)-1); G[l,K(b)].append(len(E)-1)
    def term(l,q):
        if any(math.dist(q,v)<.02 for v in vs): return True,None
        p=next((p for p in pads if l in p.L and abs(q[0]-p.x)<=p.hw+1e-3 and abs(q[1]-p.y)<=p.hh+1e-3),None); return p is not None or len(G[l,K(q)])!=2 or E[G[l,K(q)][0]][3]!=E[G[l,K(q)][1]][3],p
    used=set()
    for i,(l,a,b,w) in enumerate(E):
        if i in used: continue
        used.add(i); q=[a,b]
        for end in(1,0):
            while True:
                x=q[-1] if end else q[0]
                if term(l,x)[0]: break
                nx=[k for k in G[l,K(x)] if k not in used]
                if not nx: break
                k=nx[0]; used.add(k); y=E[k][2] if K(E[k][1])==K(x) else E[k][1]; q=q+[y] if end else [y]+q
        c=dict(n=n,l=l,w=w,q=q,pa=term(l,q[0])[1],pb=term(l,q[-1])[1]); c['s']=[[n,l,*x,*y,w] for x,y in zip(q,q[1:])]; SG+=c['s']; CH.append(c)
print('다듬을 토막',len(CH)); tot=0
for it,(W_,mn) in enumerate(((16,0),(48,4),(16,0),(48,3),(16,0))):   # 짧게, 길게 번갈아. 뒤 값은 다시 볼 최소 꺾임 수
    m=0
    for c in sorted(CH,key=lambda c:-cost(c['q'],c['pa'],c['pb'])+sum(math.dist(a,b) for a,b in zip(c['q'][:1],c['q'][-1:]))):
        if len(c['q'])-2<mn: continue
        if len(c['q'])<3 and not any(p and off(p,c['q'],e)>.03 for p,e in((c['pa'],False),(c['pb'],True))): continue
        ids={id(s) for s in c['s']}; SG=[s for s in SG if id(s) not in ids]; A,nn=table(c['l']); o=improve(c['q'],c['w'],A[nn!=c['n']],c['pa'],c['pb'],W_)
        if o: c['q']=o; c['s']=[[c['n'],c['l'],*[round(v,4) for v in x],*[round(v,4) for v in y],c['w']] for x,y in zip(o,o[1:])]; m+=1
        SG+=c['s']
    print('바퀴',it+1,'바꾼 토막',m)
def over(a,b):
    f=lambda x,y:pd(x,y,np.array([b[2:6]]))[0]; return f(a[2],a[3])<4e-3 and f(a[4],a[5])<4e-3
byl=collections.defaultdict(list)
for s in SG: byl[s[0],s[1]].append(s)
drop=set()
for g in byl.values():
    for a in g:
        if KEEP(a[0]): continue
        for b in g:
            if a is not b and id(b) not in drop and b[6]>=a[6]-1e-6 and math.hypot(b[2]-b[4],b[3]-b[5])>math.hypot(a[2]-a[4],a[3]-a[5])+1e-3 and over(a,b): drop.add(id(a)); break
print('겹친 토막 뺌',len(drop)); SG=[s for s in SG if id(s) not in drop]
KP=lambda q:(round(q[0],2),round(q[1],2))   # 비아 근처에서 끝난 선은 비아 중심까지 잇고, 비아에서 나와 0.15 안에 끝나는 꼬리는 뺀다
for v in R['vias']:
    c=(v[1],v[2])
    for l in(1,17,2):
        g=[s for s in SG if s[0]==v[0] and s[1]==l]; D=collections.Counter(k for s in g for k in(KP(s[2:4]),KP(s[4:6])))
        inpad=lambda q:any(p.net==v[0] and l in p.L and abs(q[0]-p.x)<=p.hw and abs(q[1]-p.y)<=p.hh for p in P)
        for s in g:
            for i,j in((2,4),(4,2)):
                e=s[i:i+2]; d=math.dist(e,c)
                if D[KP(e)]!=1 or not .006<d<v[4]/2 or inpad(e): continue
                if math.dist(s[j:j+2],c)<.006: SG=[t for t in SG if t is not s]; print('꼬리 뺌',v[0],l,e)
                else: SG.append([v[0],l,*e,*c,s[6]]); print('비아까지 이음',v[0],l,e)
                break
R['segs']=[s for s in SG if math.hypot(s[2]-s[4],s[3]-s[5])>1e-3]; json.dump(R,open(rt.B+'routes.json','w')); print('선',len(R['segs']),'길이',round(sum(math.hypot(s[2]-s[4],s[3]-s[5]) for s in R['segs'])))
