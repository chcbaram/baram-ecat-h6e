"""DRC 와 check.py 에 안 걸리는 모양 문제를 모아 본다. python3 route/audit.py [배선.json]
쓸모없는 비아, 끊긴 끝, 되꺾인 모서리, 잔 계단, 갈고리(가까운데 돌아가는 토막), 돌아가는 넷, 스치는 선, 고리, L3 틈을 건너는 L4 선, GND 비아가 먼 신호 비아, 보드 끝"""
import sys,os,json,math,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
f=sys.argv[1] if len(sys.argv)>1 else None; sys.argv=['x']
import rt,plan,loops
R=json.load(open(f or rt.B+'routes_board.json')); P=[p for p in plan.P if p.ref!='MH']; Z=dict(plan.ZONES); H=math.hypot; PWR=loops.power(); r2=lambda v:round(v,2)
def inP(x,y,A):
    c=False
    for i in range(len(A)):
        (a,b),(e,g)=A[i-1],A[i]
        if (b>y)!=(g>y) and x<(e-a)*(y-b)/(g-b)+a: c=not c
    return c
N=collections.defaultdict(list); V=collections.defaultdict(list)
for s in R['segs']: N[s[0]].append(s)
for v in R['vias']: V[v[0]].append(v)
out=collections.defaultdict(list)
oct_=lambda a,b:(lambda x,y:max(x,y)+(2**.5-1)*min(x,y))(abs(a[0]-b[0]),abs(a[1]-b[1]))
for n in sorted(set(N)|set(V)):
    S=N[n]; pads=[p for p in P if p.net==n]; vs=V[n]; ids=[]; G=collections.defaultdict(list); pos={}
    def node(l,p):
        for k,v in enumerate(vs):
            if H(p[0]-v[1],p[1]-v[2])<.06: pos['v',k]=(v[1],v[2]); return ('v',k)
        for k,q in enumerate(pads):
            if l in q.L and abs(p[0]-q.x)<=q.hw+.005 and abs(p[1]-q.y)<=q.hh+.005: pos['p',k]=(q.x,q.y); return ('p',k)
        for k in ids:
            if k[0]==l and H(p[0]-k[1],p[1]-k[2])<.008: return k
        ids.append((l,*p)); pos[ids[-1]]=p; return ids[-1]
    lay=collections.defaultdict(set)
    for l,a,b,i in loops.pieces(S,[(v[1],v[2]) for v in vs]):
        x,y=node(l,a),node(l,b); lay[x].add(l); lay[y].add(l)
        if x!=y: G[x].append((y,l,a,b,S[i][6])); G[y].append((x,l,b,a,S[i][6]))
    for k,v in enumerate(vs):
        if n=='GND': continue
        L=set(lay['v',k])|{l for q in pads for l in q.L if l in(1,2) and abs(v[1]-q.x)<q.hw and abs(v[2]-q.y)<q.hh}|{s[1] for s in S if rt and min(s[2],s[4])-.4<v[1]<max(s[2],s[4])+.4 and min(s[3],s[5])-.4<v[2]<max(s[3],s[5])+.4 and abs((s[4]-s[2])*(v[2]-s[3])-(s[5]-s[3])*(v[1]-s[2]))/(H(s[4]-s[2],s[5]-s[3]) or 1)<s[6]/2}
        if n in Z and inP(v[1],v[2],Z[n]): L.add(16)
        if len(L)<2: out['한 층에만 이어진 비아'].append((n,r2(v[1]),r2(v[2])))
    for x in list(G):
        e=G[x]
        if x[0] in('v','p'): continue
        if len(e)==1:
            w=e[0][4]
            if not any(H(pos[x][0]-v[1],pos[x][1]-v[2])<v[4]/2 for v in vs) and not any(abs(pos[x][0]-q.x)<=q.hw+w/2 and abs(pos[x][1]-q.y)<=q.hh+w/2 for q in pads): out['끊긴 끝'].append((n,x[0],r2(x[1]),r2(x[2])))
        if len(e)==2:
            d=[(q[3][0]-q[2][0],q[3][1]-q[2][1]) for q in e]; c=(d[0][0]*d[1][0]+d[0][1]*d[1][1])/((H(*d[0])*H(*d[1])) or 1)
            if c>-.1: out['90도 이상 되꺾인 모서리'].append((n,x[0],r2(x[1]),r2(x[2])))
    # 토막: 패드·비아·갈림길 사이
    st={x for x in G if x[0] in('v','p') or len(G[x])!=2}; seen=set()
    for x in sorted(st,key=str):
        for e in G[x]:
            path=[pos[x]]; L=0; pr=x; cur=e; q=[]
            while True:
                q.append(cur); L+=H(cur[2][0]-cur[3][0],cur[2][1]-cur[3][1]); y=cur[0]; path.append(cur[3])
                if y in st: break
                nx=[t for t in G[y] if not(t[0]==pr and t[3]==cur[2])]
                if not nx: break
                pr,cur=y,nx[0]
            k=tuple(sorted((str(x),str(y))))+(round(L,3),)
            if k in seen: continue
            seen.add(k); a,b=path[0],path[-1]; o=oct_(a,b)
            if n!='GND' and L-o>.45 and L>1.35*o and L<12: out['가까운데 돌아가는 토막'].append((n,q[0][1],r2(L),r2(o),(r2(a[0]),r2(a[1])),(r2(b[0]),r2(b[1]))))
            for i in range(1,len(q)-1):
                l=H(q[i][2][0]-q[i][3][0],q[i][2][1]-q[i][3][1]); u=[(t[3][0]-t[2][0],t[3][1]-t[2][1]) for t in(q[i-1],q[i+1])]; m=[H(*t) for t in u]
                if l<.16 and min(m)>.2 and (u[0][0]*u[1][0]+u[0][1]*u[1][1])/(m[0]*m[1])>.98: out['잔 계단(0.16 미만)'].append((n,q[i][1],r2(l),r2(q[i][2][0]),r2(q[i][2][1])))
    if n and n!='GND' and n not in Z and len(pads)>1:
        T=[pads[0]]; rest=pads[1:]; M=0
        while rest: d,q=min(((min(oct_((p.x,p.y),(t.x,t.y)) for t in T),i) for i,p in enumerate(rest)),key=lambda t:t[0]); M+=d; T.append(rest.pop(q))
        L=sum(H(s[4]-s[2],s[5]-s[3]) for s in S)
        if L-M>5 and L>1.3*M: out['돌아가는 넷'].append((n,'길이',r2(L),'가장 짧은 길',r2(M)))
    if n and n!='GND' and n not in Z:
        for s in S:
            if s[1]!=2 or rt.K.NL!=4: continue
            m=max(2,int(H(s[4]-s[2],s[5]-s[3])/.1)); w=[next((z for z,A in plan.ZONES if inP(s[2]+(s[4]-s[2])*t/m,s[3]+(s[5]-s[3])*t/m,A)),'GND') for t in range(m+1)]; w=[a for i,a in enumerate(w) if i==0 or a!=w[i-1]]
            if len(set(w))>1: out['L3 영역 경계를 건너는 L4 선'].append((n,'>'.join(w),(r2(s[2]),r2(s[3])),(r2(s[4]),r2(s[5]))))
        if plan.FAST and n.startswith(tuple(plan.FAST)):
            for v in vs:
                d=min(H(v[1]-g[1],v[2]-g[2]) for g in V['GND'])
                if d>1.6: out['빠른 신호 비아에서 GND 비아가 1.6 넘게 먼 곳'].append((n,r2(v[1]),r2(v[2]),r2(d)))
e=min(min(rt.W2-abs(s[i])-s[6]/2 for i in(2,4)) for s in R['segs']),min(min(rt.H2-abs(s[i])-s[6]/2 for i in(3,5)) for s in R['segs']),min(min(rt.W2-abs(v[1]),rt.H2-abs(v[2]))-v[4]/2 for v in R['vias'])
if min(e)<.3: out['보드 끝에서 0.3 안'].append(tuple(map(r2,e)))
for x in loops.graze(R,P): out['스치는 같은 넷'].append(x)
for n,_ in loops.find(R,P):
    if n not in PWR: out['고리'].append((n,))
for k in('한 층에만 이어진 비아','끊긴 끝','90도 이상 되꺾인 모서리','잔 계단(0.16 미만)','가까운데 돌아가는 토막','돌아가는 넷','스치는 같은 넷','고리','L3 영역 경계를 건너는 L4 선','빠른 신호 비아에서 GND 비아가 1.6 넘게 먼 곳','보드 끝에서 0.3 안'):
    print(k,len(out[k])); [print('  ',*x) for x in sorted(set(out[k]),key=str)[:int(os.environ.get("N","45"))]]
