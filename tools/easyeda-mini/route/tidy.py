"""모서리 다듬기: 직각을 짧은 45도로. 패드에 들어가는 구간은 패드 밖 0.05 까지 중심축 위에 남긴다. build/routes_raw.json -> build/routes.json"""
import sys,os,json,math,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import rt,plan
R=json.load(open(rt.B+'routes_raw.json')); segs=[list(s) for s in R['segs']]; vias=R['vias']; P=plan.P
sys.argv=['x',rt.B+'routes_raw.json']; import check as C
K=lambda x,y:(round(x,3),round(y,3))
# 1) 같은 선에 겹친 조각 정리
u=[]; seen=set()
for s in segs:
    if math.hypot(s[2]-s[4],s[3]-s[5])<1e-4: continue
    k=(s[0],s[1],*sorted((K(s[2],s[3]),K(s[4],s[5]))),s[6])
    if k not in seen: seen.add(k); u.append(s)
segs=u
base=len(plan.segs); man={(s[0],s[1],*sorted((K(s[2],s[3]),K(s[4],s[5])))) for s in plan.segs}
def ends():
    e=collections.defaultdict(list)
    for i,s in enumerate(segs):
        for j in(2,4): e[s[0],s[1],K(s[j],s[j+1])].append((i,j))
    return e
V={(v[0],K(v[1],v[2])) for v in vias}
def pads_at(n,l,x,y,m=0): return [p for p in P if p.net==n and l in p.L and abs(x-p.x)<=p.hw+m and abs(y-p.y)<=p.hh+m]
def mid(n,l,x,y,skip):   # 다른 선의 중간에 붙은 자리(T)인가
    return any(k not in skip and s[0]==n and s[1]==l and C.sd((x,y),(s[2],s[3]),(s[4],s[5]))<2e-3 for k,s in enumerate(segs))
def clear(n,l,a,b,w,g=.152):
    for s in segs:
        if s[0]!=n and s[1]==l and C.ss(a,b,(s[2],s[3]),(s[4],s[5]))-w/2-s[6]/2<g: return False
    for v in vias:
        if v[0]!=n and C.sd((v[1],v[2]),a,b)-w/2-v[4]/2<.152: return False
    for p in P:
        if p.net!=n and l in p.L and C.padd(p,a,b)-w/2<(.2 if p.hole else .154): return False
    return True
def room(s,j,n,l):   # 모서리 쪽 끝에서 잘라 낼 수 있는 길이
    a=(s[j],s[j+1]); o=(s[6-j],s[7-j]); L=math.hypot(a[0]-o[0],a[1]-o[1]); m=L/2
    ax=0 if abs(a[1]-o[1])<1e-6 else 1
    if pads_at(n,l,*o): m=L
    for p in P:   # 이 선이 지나는 자기 패드의 바깥 가장자리까지
        if p.net==n and l in p.L and C.rs((p.x-p.hw,p.y-p.hh,p.x+p.hw,p.y+p.hh),a,o)==0:
            h=p.hw if ax==0 else p.hh; m=min(m,abs(a[ax]-(p.x,p.y)[ax])-h-.05)
    return m
cut=0
def corners(g=.152,lo=.08):
    global segs,cut
    E=ends(); new=[]
    for (n,l,k),L in sorted(E.items()):
        if len(L)!=2 or (n,k) in V: continue
        (i,a),(j,b)=L; s,t=segs[i],segs[j]
        ds=(s[6-a]-s[a],s[7-a]-s[a+1]); dt=(t[6-b]-t[b],t[7-b]-t[b+1])
        if min(map(abs,ds))>1e-4 or min(map(abs,dt))>1e-4 or abs(ds[0]*dt[0]+ds[1]*dt[1])>1e-6: continue   # 직각만
        if pads_at(n,l,s[a],s[a+1],.01) or mid(n,l,s[a],s[a+1],(i,j)): continue
        w=min(s[6],t[6]); c=min(.6 if w>.3 else .5,room(s,a,n,l),room(t,b,n,l)); 
        ls,lt=math.hypot(*ds),math.hypot(*dt)
        while c>=lo:
            p=(s[a]+ds[0]/ls*c,s[a+1]+ds[1]/ls*c); q=(t[b]+dt[0]/lt*c,t[b+1]+dt[1]/lt*c)
            if clear(n,l,p,q,max(s[6],t[6]),g) and not any(k2 not in(i,j) and z[0]==n and z[1]==l and (C.sd((z[2],z[3]),(s[a],s[a+1]),p)<2e-3 or C.sd((z[4],z[5]),(s[a],s[a+1]),p)<2e-3 or C.sd((z[2],z[3]),(t[b],t[b+1]),q)<2e-3 or C.sd((z[4],z[5]),(t[b],t[b+1]),q)<2e-3) for k2,z in enumerate(segs)): break
            c-=.05
        if c<lo: continue
        s[a],s[a+1]=round(p[0],4),round(p[1],4); t[b],t[b+1]=round(q[0],4),round(q[1],4); new.append([n,l,*s[a:a+2],*t[b:b+2],w if s[6]!=t[6] else s[6]]); cut+=1
    segs=[s for s in segs+new if math.hypot(s[2]-s[4],s[3]-s[5])>1e-4]
corners()
# 짧은 직각 계단(패드 중심과 배선 격자가 0.05~0.3 어긋난 곳)은 한 번에 비스듬히 건넌다. 패드 쪽 선은 두고 반대쪽 선을 줄인다
def on(q,a,b): return C.sd(q,a,b)<2e-3
def jogs():
    E=ends(); L=[(math.hypot(s[2]-s[4],s[3]-s[5]),i) for i,s in enumerate(segs)]
    for d,i in sorted(L):
        if d>=.35: break
        s=segs[i]; n,l=s[:2]; J=(s[4]-s[2],s[5]-s[3]); nb=[]
        if min(map(abs,J))>1e-4: continue
        for a in(2,4):
            q=(s[a],s[a+1]); o=[z for z in E[n,l,K(*q)] if z[0]!=i]
            if len(o)!=1 or (n,K(*q)) in V or pads_at(n,l,*q,.01) or mid(n,l,*q,(i,o[0][0])): break
            k,b=o[0]; t=segs[k]; u=(t[6-b]-t[b],t[7-b]-t[b+1]); m=math.hypot(*u)
            if abs(u[0]*J[0]+u[1]*J[1])>1e-6: break
            nb.append((k,b,(u[0]/m,u[1]/m),m,q,bool(pads_at(n,l,t[6-b],t[7-b]))))
        if len(nb)<2 or nb[0][2][0]*nb[1][2][0]+nb[0][2][1]*nb[1][2][1]>-.99: continue   # 되돌아오는 모양은 뺀다
        nb.sort(key=lambda z:(z[5],-z[3]))   # 패드가 없는 쪽, 긴 쪽부터
        for f in(1,0,.5):
            cut2=(d*f,d-d*f); e=[]; ok=True
            for (k,b,u,m,q,pad),c in zip(nb,cut2):
                r=(round(q[0]+u[0]*c,4),round(q[1]+u[1]*c,4)); e.append(r)
                if c and (m<c+.05 or pads_at(n,l,*r,.049) or any(j not in(i,k) and z[0]==n and z[1]==l and (on((z[2],z[3]),q,r) or on((z[4],z[5]),q,r)) for j,z in enumerate(segs)) or any(v[0]==n and C.sd((v[1],v[2]),q,r)<1e-3 for v in vias)): ok=False
            if ok and clear(n,l,*e,s[6]): break
        else: print('  남은 계단',n,round(s[2],2),round(s[3],2),round(d,2)); continue
        for (k,b,*_),r in zip(nb,e): segs[k][b],segs[k][b+1]=r
        s[2:6]=[*e[0],*e[1]]; return True
    return False
# 한쪽 귀만 깎인 계단: 나란한 두 선 A, B 사이가 (비스듬한 선 D + 짧은 직각 토막 J). J 를 없애고 D 를 그만큼 늘인다
def half():
    E=ends(); L=[(math.hypot(s[2]-s[4],s[3]-s[5]),i) for i,s in enumerate(segs)]
    def nxt(i,a):
        s=segs[i]; q=(s[a],s[a+1]); o=[z for z in E[s[0],s[1],K(*q)] if z[0]!=i]
        return None if len(o)!=1 or (s[0],K(*q)) in V or pads_at(s[0],s[1],*q,.01) or mid(s[0],s[1],*q,(i,o[0][0])) else o[0]
    U=lambda s,b:((s[6-b]-s[b])/math.hypot(s[2]-s[4],s[3]-s[5]),(s[7-b]-s[b+1])/math.hypot(s[2]-s[4],s[3]-s[5]))
    for d,i in sorted(L):
        if d>=.35: break
        s=segs[i]; n,l=s[:2]
        if min(abs(s[4]-s[2]),abs(s[5]-s[3]))>1e-4: continue
        for a in(2,4):
            B,D=nxt(i,a),nxt(i,6-a)   # a 쪽이 직각(B), 반대쪽이 비스듬한 선(D)
            if not B or not D: continue
            j=U(s,a); b=U(segs[B[0]],B[1]); dd=U(segs[D[0]],D[1])
            if abs(b[0]*j[0]+b[1]*j[1])>1e-3 or abs(dd[0]*j[0]+dd[1]*j[1]-.7071)>.01 or dd[0]*b[0]+dd[1]*b[1]>-.7: continue
            A=nxt(D[0],6-D[1])
            z=segs[D[0]]; pa=(z[6-D[1]],z[7-D[1]]); pb=(s[a],s[a+1]); kb,eb=B; ka=ea=None; u=U(segs[A[0]],A[1]) if A else (0,0)
            if u[0]*b[0]+u[1]*b[1]<-.99: ka,ea=A   # A 와 B 가 나란하면 어느 쪽을 줄여도 된다. 아니면 B 만
            for k,e,q,w in sorted([(kb,eb,pb,b)]+([(ka,ea,pa,u)] if ka is not None else []),key=lambda z:bool(pads_at(n,l,segs[z[0]][6-z[1]],segs[z[0]][7-z[1]]))):
                t=segs[k]; m=math.hypot(t[2]-t[4],t[3]-t[5]); r=(round(q[0]+w[0]*d,4),round(q[1]+w[1]*d,4)); x,y=(r,pa) if k==kb else (pb,r)
                if m<d+.05 or pads_at(n,l,*r,.049) or any(h not in(i,k,D[0]) and z[0]==n and z[1]==l and (on((z[2],z[3]),q,r) or on((z[4],z[5]),q,r)) for h,z in enumerate(segs)) or any(v[0]==n and C.sd((v[1],v[2]),q,r)<1e-3 for v in vias) or not clear(n,l,x,y,s[6],.12): continue
                t[e],t[e+1]=r; s[2:6]=[*x,*y]; del segs[D[0]]; return True
    return False
nj=nh=0
while jogs(): nj+=1
while half(): nh+=1
k=cut; corners(.12,.04)
while half(): nh+=1
print('비스듬히 바꾼 계단',nj,'+',nh,'늦게 깎은 모서리',cut-k)
# 핀보다 두꺼운 선은 핀 위와 바로 바깥까지 핀 폭으로 줄인다. 두꺼운 쪽의 둥근 끝이 패드에 닿지 않게 (폭/2 + 0.1) 띄운다
def neck(s):
    n,l,x1,y1,x2,y2,w=s; h=abs(y1-y2)<1e-6; L=math.hypot(x2-x1,y2-y1)
    if not h and abs(x1-x2)>1e-6: return [s]
    u=(lambda x,y:x) if h else (lambda x,y:y); lo,hi=sorted((u(x1,y1),u(x2,y2))); cut=[]
    for p in P:
        if p.net!=n or l not in p.L or p.ref=='MH' or C.rs((p.x-p.hw,p.y-p.hh,p.x+p.hw,p.y+p.hh),(x1,y1),(x2,y2))>0: continue
        c,k,a=(p.x,p.hw,2*p.hh) if h else (p.y,p.hh,2*p.hw)
        if w>a+.005: m=k+w/2+.1; cut.append((max(lo,c-m),min(hi,c+m),round(a,3)))
    if not cut: return [s]
    t=sorted({lo,hi,*(v for q in cut for v in q[:2])}); out=[]
    for a,b in zip(t,t[1:]):
        if b-a<1e-4: continue
        W=min([q[2] for q in cut if q[0]<=(a+b)/2<=q[1]] or [w])
        if W==w and b-a<.25: W=min(q[2] for q in cut)   # 남는 두꺼운 토막이 너무 짧으면 그대로 좁게
        if out and out[-1][2]==W: out[-1][1]=b
        else: out.append([a,b,W])
    return [[n,l,*((round(a,4),y1,round(b,4),y1) if h else (x1,round(a,4),x1,round(b,4))),W] for a,b,W in out]
k=len(segs); segs=[q for s in segs for q in neck(s)]; print('핀 폭으로 줄인 곳',len(segs)-k)
json.dump(dict(segs=segs,vias=vias),open(rt.B+'routes.json','w')); print('모서리',cut,'선',len(segs),'비아',len(vias))
