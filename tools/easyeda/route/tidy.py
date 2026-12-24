"""삐뚤한 짧은 선 다듬기. 0/45/90° 가 아닌 선을 없애고 선이 패드·비아 중심으로 곧게 들어가게 한다. 비아는 옮기지 않는다.
python3 route/tidy.py <routes.json> <out.json>   (이더넷·USB0 페어는 나란한 긴 구간을 옮기지 않고 끝만 고친다)"""
import json,math,sys,os,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import model,check
m=.0254; R=json.load(open(sys.argv[1])); M=model.build(); DP={v for d in M['diffpairs'].values() for v in d.values()}; E=.004; HS={n for n in DP if not n.startswith('DBG')}
seg={}; idn=[0]; G=collections.defaultdict(set); SH={}
def cells(q): return [(x,y) for x in range(int(q.bb[0]-.35),int(q.bb[2]+.35)+1) for y in range(int(q.bb[1]-.35),int(q.bb[3]+.35)+1)]
def put(q):
    i=idn[0]; idn[0]+=1; SH[i]=q
    for c in cells(q): G[c].add(i)
    return i
def rem(i):
    for c in cells(SH[i]): G[c].discard(i)
    del SH[i]; seg.pop(i,None)
def mk(n,l,a,b,w): return check.S('trk',n,{l},[a,b],w/2,False,'t')
def add(n,l,a,b,w): i=put(mk(n,l,a,b,w)); seg[i]=(n,l,a,b,w); return i
for q in check.shapes(M,dict(segs=[],vias=R['vias'])): put(q)
for s in R['segs']: add(s['net'],s['layer'],(s['x1']*m,-s['y1']*m),(s['x2']*m,-s['y2']*m),s['w']*m)
near=lambda q:{i for c in cells(q) for i in G[c]}
same=lambda a,b:math.dist(a,b)<E
def oct_(a,b): dx,dy=abs(a[0]-b[0]),abs(a[1]-b[1]); return min(dx,dy)<E or abs(dx-dy)<E
def free(i,p):
    """p 에서 이 선과 만나는 선이 하나뿐이고 비아·패드 중심이 아니면 그 선의 번호"""
    n,l,*_=seg[i]; r=[]
    for j in near(check.S('x',n,{l},[p],.01)):
        if j==i or SH[j].net!=n or l not in SH[j].L: continue
        q=SH[j]
        if q.k=='trk':
            if same(seg[j][2],p) or same(seg[j][3],p): r.append(j)
            elif check.dist(q,check.S('x',n,{l},[p],0))<-.001: return None
        elif q.k=='via' and math.dist(q.P[0],p)<.02 or q.k=='pad' and math.dist(check.mid(q),p)<.02: return None
    return r[0] if len(r)==1 and seg[r[0]][4]==seg[i][4] else None
other=lambda j,p: seg[j][3] if same(seg[j][2],p) else seg[j][2]
def ways(a,b):          # a→b 를 직각+45° 두 토막으로
    dx,dy=b[0]-a[0],b[1]-a[1]; k=min(abs(dx),abs(dy)); sx,sy=math.copysign(k,dx),math.copysign(k,dy)
    if oct_(a,b): return [[a,b]]
    return [[a,(a[0]+sx,a[1]+sy),b],[a,(b[0]-sx,b[1]-sy),b]]
def cross(p,d,a,b):     # 점 p 방향 d 직선과 직선 ab 의 교점
    e=(b[0]-a[0],b[1]-a[1]); z=d[0]*e[1]-d[1]*e[0]
    if abs(z)<1e-9: return None
    t=((a[0]-p[0])*e[1]-(a[1]-p[1])*e[0])/z; return (p[0]+t*d[0],p[1]+t*d[1])
def need(a,b): return .2995 if 'npth' in(a.k,b.k) else .1519 if 'pad' in(a.k,b.k) else .1019
def stop(p,q,n,l):       # 패드 중심 p 대신, q 에서 곧게 들어와 멈추는 점(중심에서 0.13 이내, 패드 안쪽)
    pad=next((SH[j] for j in near(check.S('x',n,{l},[p],.01)) if SH[j].k=='pad' and SH[j].net==n and l in SH[j].L and math.dist(check.mid(SH[j]),p)<.02),None); out=[]
    if pad:
        for t in((p[0],q[1]),(q[0],p[1]),*(((p[0]+q[0]+g*(p[1]-q[1]))/2,(p[1]+q[1]+g*(p[0]-q[0]))/2) for g in(1,-1))):
            if .001<math.dist(t,p)<.012 and math.dist(t,q)>.05 and oct_(t,q) and check.dist(check.S('x',n,{l},[t],.06),pad)<=(-1 if pad.poly else -.12): out.append(t)
    return out
def ok(old,P,n,l,w):
    new=[mk(n,l,a,b,w) for a,b in zip(P,P[1:]) if not same(a,b)]
    if not new: return False
    touch=set()
    for i in old:
        for j in near(SH[i]):
            if j not in old and SH[j].net==n and SH[j].L&SH[i].L and check.dist(SH[i],SH[j])<=.001: touch.add(j)
    for q in new:
        for j in near(q):
            o=SH[j]
            if o.net==n or not o.L&q.L: continue
            d=check.dist(q,o); c=need(q,o)
            if o.net in DP or o.net[:4]=='XTAL' or n[:4]=='XTAL': c=max(c,min(.2,min(check.dist(SH[i],o) for i in old)-.002))
            if d<c: return False
    Q=new+[SH[j] for j in touch]; par=list(range(len(Q)))       # 전에 붙어 있던 것이 모두 다시 붙는가
    def fd(i):
        while par[i]!=i: i=par[i]
        return i
    for i in range(len(Q)):
        for j in range(i):
            if Q[i].L&Q[j].L and check.dist(Q[i],Q[j])<=-.02: par[fd(i)]=fd(j)
    return len({fd(i) for i in range(len(Q))})==1
def score(P,tail):
    P=[p for k,p in enumerate(P) if k==0 or not same(p,P[k-1])]; L=[math.dist(a,b) for a,b in zip(P,P[1:])]; v=[(b[0]-a[0],b[1]-a[1]) for a,b in zip(P,P[1:])]+([tail] if tail else [])
    ac=sum(a[0]*b[0]+a[1]*b[1]<-1e-6 for a,b in zip(v,v[1:])); return 100*sum(not oct_(a,b) for a,b in zip(P,P[1:]))+10*ac+len(L)+3*sum(max(0,.12-x)/.12 for x in L)+.3*sum(L)
def hooks():       # 한쪽 끝이 패드 중심인 0.15 미만 토막: 옆 선과 함께 다시 푼다
    r=[]
    for i,(n,l,a,b,w) in seg.items():
        if n in HS or math.dist(a,b)>=.15: continue
        for p,q in((a,b),(b,a)):
            if any(SH[j].k=='pad' and SH[j].net==n and l in SH[j].L and math.dist(check.mid(SH[j]),p)<.02 for j in near(check.S('x',n,{l},[p],.01))) and free(i,q) is not None: r.append((i,p,q)); break
    return r
bad0=sum(not oct_(s[2],s[3]) for s in seg.values() if 1); left=[]
for it in range(4):
    ch=0; left=[]
    for i in [i for i,s in seg.items() if 1 and not oct_(s[2],s[3])]:
        if i not in seg: continue
        n,l,a,b,w=seg[i]; C=[]
        for p,q in((a,b),(b,a)):
            C+=[((i,),W,None) for W in ways(p,q)]+[((i,),[t,q],None) for t in stop(p,q,n,l)]; j=free(i,q)
            if j is None: continue
            h=other(j,q); k=free(j,h); k=None if k==i else k; g=other(k,h) if k is not None else None
            C+=[((i,j),W,(g[0]-h[0],g[1]-h[1]) if g else None) for W in ways(p,h)]+[((i,j),[t,h],None) for t in stop(p,h,n,l)]
            if g:
                C+=[((i,j,k),W,None) for W in ways(p,g)]; x=cross(p,(h[0]-q[0],h[1]-q[1]),h,g)
                if x and math.dist(x,h)<.7 and (g[0]-x[0])*(g[0]-h[0])+(g[1]-x[1])*(g[1]-h[1])>=0 and (x[0]-p[0])*(h[0]-q[0])+(x[1]-p[1])*(h[1]-q[1])>=0: C.append(((i,j,k),[p,x,g],None))
        if n in HS:        # 새 선의 끝 토막이 원래 옆 선 위에 놓이는 것만
            def on(o,P):
                if len(o)==1: return True
                if len(o)>2 or len(P)<3: return False
                a_,b_=seg[o[1]][2],seg[o[1]][3]; L=math.dist(a_,b_); d=lambda x:abs((x[0]-a_[0])*(b_[1]-a_[1])-(x[1]-a_[1])*(b_[0]-a_[0]))/L
                return d(P[-1])<E and d(P[-2])<E
            C=[c for c in C if on(c[0],c[1])]
        ref=lambda o:sum(1+.3*math.dist(seg[z][2],seg[z][3]) for z in o)
        C.sort(key=lambda c:score(c[1],c[2])-ref(c[0]))
        for o,P,_ in C:
            if ok(o,P,n,l,w):
                for z in o: rem(z)
                for u,v in zip(P,P[1:]):
                    if not same(u,v): add(n,l,u,v,w)
                ch+=1; break
        else: left.append((n,l,tuple(round(v,2) for v in a),tuple(round(v,2) for v in b)))
    if not ch: break
h0=hooks()
for i,p,q in h0:
    if i not in seg: continue
    n,l,_,_,w=seg[i]; j=free(i,q)
    if j is None: continue
    h=other(j,q); k=free(j,h); g=other(k,h) if k not in(None,i) else None; C=[((i,j),[t,h],None) for t in stop(p,h,n,l)]
    if g:
        x=cross(p,(h[0]-q[0],h[1]-q[1]),h,g)
        if x and math.dist(x,h)<.3 and (g[0]-x[0])*(g[0]-h[0])+(g[1]-x[1])*(g[1]-h[1])>0 and (x[0]-p[0])*(h[0]-q[0])+(x[1]-p[1])*(h[1]-q[1])>0: C.insert(0,((i,j,k),[p,x,g],None))
    for o,P,_ in C:
        if all(oct_(u,v) for u,v in zip(P,P[1:])) and ok(o,P,n,l,w):
            for z in o: rem(z)
            for u,v in zip(P,P[1:]):
                if not same(u,v): add(n,l,u,v,w)
            break
print('갈고리',len(h0),'→',len(hooks()))
# ---- 패드로 들어가는 모양: 패드 밖에서 꺾고 중심으로 곧게. 패드 옆으로 삐져나온 양과 패드 안에서 꺾인 곳을 줄인다
def box(q): return (min(p[0] for p in q.P)-q.r,min(p[1] for p in q.P)-q.r,max(p[0] for p in q.P)+q.r,max(p[1] for p in q.P)+q.r)
def ugly(P,w,B):
    c=((B[0]+B[2])/2,(B[1]+B[3])/2); hx,hy=(B[2]-B[0])/2,(B[3]-B[1])/2; r=w/2; o=0
    ax=lambda x:abs(x[1]-c[1])<.012 if hx>=hy else abs(x[0]-c[0])<.012      # 패드 긴 축 위의 점: 여기서 비스듬히 나가는 모양은 괜찮다
    for x in P[1:-1]: o+=(.4 if ax(x) else 1.5)*(abs(x[0]-c[0])<hx+r*.4 and abs(x[1]-c[1])<hy+r*.4 and not same(x,c))
    for a,b in zip(P,P[1:]):
        dx,dy=abs(a[0]-b[0]),abs(a[1]-b[1])
        if dy<E and dx>E: ov=min(max(a[0],b[0]),B[2])-max(min(a[0],b[0]),B[0]); ex=abs(a[1]-c[1])+r-max(hy,r); lim=abs(a[1]-c[1])<hy+r
        elif dx<E and dy>E: ov=min(max(a[1],b[1]),B[3])-max(min(a[1],b[1]),B[1]); ex=abs(a[0]-c[0])+r-max(hx,r); lim=abs(a[0]-c[0])<hx+r
        else: continue
        if ov>.02 and ex>.012 and lim: o+=min(2.5,.4+100*ex*ov)
    inn=lambda x:abs(x[0]-c[0])<hx and abs(x[1]-c[1])<hy
    for a,b in zip(P,P[1:]):      # 패드 경계를 넘는 토막의 중심선이 패드 중심을 지나야 한다
        if inn(a)!=inn(b) and math.dist(a,b)>E:
            if min(abs(a[0]-b[0]),abs(a[1]-b[1]))>E and ax(a if inn(a) else b): continue
            d=abs((c[0]-a[0])*(b[1]-a[1])-(c[1]-a[1])*(b[0]-a[0]))/math.dist(a,b); o+=2.5*(d>.012)
    return o
def ends():
    for i,(n,l,a,b,w) in list(seg.items()):
        if n in HS or i not in seg: continue
        for p,q in((a,b),(b,a)):
            pad=next((SH[j] for j in near(check.S('x',n,{l},[p],.01)) if SH[j].k=='pad' and SH[j].net==n and l in SH[j].L and not SH[j].hole and not SH[j].name.startswith('U1.') and min(box(SH[j])[2]-box(SH[j])[0],box(SH[j])[3]-box(SH[j])[1])<1.2 and check.dist(check.S('x',n,{l},[p],0),SH[j])<=0),None)
            if pad: yield i,p,q,pad
def chain(i,p,q):
    V=[p,q]; I=[i]
    while len(V)<5:
        j=free(I[-1],V[-1])
        if j is None or j in I: break
        I.append(j); V.append(other(j,V[-1]))
    return I,V
def via(p,n): return any(SH[j].k=='via' and SH[j].net==n and math.dist(SH[j].P[0],p)<.02 for j in near(check.S('x',n,{1,2},[p],.01)))
def hid(P): return 1+3*max(0,.12-math.dist(P[-1],P[-2]))/.12 if len(P)>2 and math.dist(P[-1],P[-2])<.2 else 0
def polish():
    ch=0; tot=0
    for i,p,q,pad in ends():
        if i not in seg: continue
        n,l,_,_,w=seg[i]; B=box(pad); c=((B[0]+B[2])/2,(B[1]+B[3])/2); I,V=chain(i,p,q); u0=ugly(V,w,B)
        if u0<.3: continue
        best=None
        for t in range(1,len(V)):
            T=V[t]; tail=(V[t+1][0]-T[0],V[t+1][1]-T[1]) if t+1<len(V) else None; r=w/2; X=[]
            hx,hy=(B[2]-B[0])/2,(B[3]-B[1])/2
            for W in ways(c,T): X.append(W)
            if t==len(V)-1 and any(SH[j].k=='pad' and SH[j].net==n and l in SH[j].L and SH[j] is not pad and check.dist(check.S('x',n,{l},[T],w/2),SH[j])<=0 for j in near(check.S('x',n,{l},[T],.01))): X+=[('S',[c,(c[0],T[1])]),('S',[c,(T[0],c[1])])]
            for x in stop(c,T,n,l): X.append([x,T])
            for k in(.45,1.0):
                for x in((c[0]-hx-r*k,c[1]),(c[0]+hx+r*k,c[1]),(c[0],c[1]-hy-r*k),(c[0],c[1]+hy+r*k)): X+=[[c]+W for W in ways(x,T)]
            if t+1<len(V):
                for d in((1,0),(0,1),(1,1),(1,-1)):
                    x=cross(c,d,T,V[t+1])
                    if x and math.dist(x,T)<.6 and (V[t+1][0]-x[0])*tail[0]+(V[t+1][1]-x[1])*tail[1]>0: X.append(('A',[c,x,V[t+1]],t+1))
            base=score(V[:t+1],tail)+u0
            for P in X:
                tt,tl=t,tail
                sl=P[0]=='S'; P=P[1] if sl else P
                if P[0]=='A': _,P,tt=P; tl=(V[tt+1][0]-V[tt][0],V[tt+1][1]-V[tt][1]) if tt+1<len(V) else None; bs=score(V[:tt+1],tl)+u0
                else: bs=base
                P=[x for k,x in enumerate(P) if k==0 or not same(x,P[k-1])]
                if len(P)<2 or not all(oct_(a,b) for a,b in zip(P,P[1:])): continue
                g=bs-score(P,tl)-ugly(P+V[tt+1:],w,B)+(hid(P) if via(P[-1],n) else 0)
                if g>.25 and (best is None or g>best[0]) and ok(tuple(I[:tt]),P,n,l,w): best=(g,I[:tt],P)
        if best:
            for z in best[1]: rem(z)
            for a,b in zip(best[2],best[2][1:]): add(n,l,a,b,w)
            ch+=1
    return ch
def count(): return sum(ugly(chain(i,p,q)[1],seg[i][4],box(d))>=.3 for i,p,q,d in ends())
u0=count()
for _ in range(9):
    if not polish(): break
# 패드 안에만 있는 남은 토막 지우기
def spare(i):
    n,l,p,q,w=seg[i]; pad=next((SH[j] for j in near(SH[i]) if SH[j].k=='pad' and SH[j].net==n and l in SH[j].L and all(check.dist(check.S('x',n,{l},[z],0),SH[j])<=0 for z in(p,q))),None)
    if not pad: return False
    Q=[SH[j] for j in near(SH[i]) if j!=i and SH[j].net==n and SH[j].L&SH[i].L and check.dist(SH[i],SH[j])<=.001]; got=[pad]
    while 1:
        z=[x for x in Q if x not in got and any(x.L&y.L and check.dist(x,y)<=-.02 for y in got)]
        if not z: return all(x in got for x in Q)
        got+=z
dead=[i for i in list(seg) if seg[i][0] not in HS and spare(i)]
for i in dead:
    if spare(i): rem(i)
print('지운 토막',len(dead))
print('패드 중심에 곧게 들어가지 않는 곳',u0,'→',count(),[(d.name,n) for i,p,q,d in ends() for n in[seg[i][0]] if ugly(chain(i,p,q)[1],seg[i][4],box(d))>=.3][:40])
f=lambda v:round(v/m,3)
json.dump(dict(segs=[dict(net=n,layer=l,x1=f(a[0]),y1=f(-a[1]),x2=f(b[0]),y2=f(-b[1]),w=f(w)) for n,l,a,b,w in seg.values()],vias=R['vias']),open(sys.argv[2],'w'))
print('삐뚤한 선',bad0,'→',sum(not oct_(s[2],s[3]) for s in seg.values() if 1),'선',len(R['segs']),'→',len(seg)); print('남음',left[:20])
