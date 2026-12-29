"""한 넷 안에서 갈라졌다 다시 붙는 선(고리)을 찾는다. python3 route/loops.py [배선.json]. 전원·GND 는 일부러 겹치는 곳이 많아 따로 센다"""
import sys,os,json,math,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import rt,plan
def pieces(segs,pts=()):
    """선을 서로 만나는 자리에서 자른다: [(층, (x,y), (x,y), 원래 선 번호)]"""
    out=[]
    for i,s in enumerate(segs):
        a,b=(s[2],s[3]),(s[4],s[5]); d=(b[0]-a[0],b[1]-a[1]); L=math.hypot(*d); T={0.,1.}
        if L<1e-4: continue
        for j,t in enumerate(segs):
            if j==i or t[1]!=s[1]: continue
            for q in((t[2],t[3]),(t[4],t[5])):
                k=((q[0]-a[0])*d[0]+(q[1]-a[1])*d[1])/L/L
                if 0<k<1 and math.hypot(a[0]+k*d[0]-q[0],a[1]+k*d[1]-q[1])<.006: T.add(k)
            e=(t[4]-t[2],t[5]-t[3]); D=d[0]*e[1]-d[1]*e[0]
            if abs(D)>1e-9:
                u=((t[2]-a[0])*e[1]-(t[3]-a[1])*e[0])/D; v=((t[2]-a[0])*d[1]-(t[3]-a[1])*d[0])/D
                if 0<u<1 and 0<=v<=1: T.add(u)
        for q in pts:
            k=((q[0]-a[0])*d[0]+(q[1]-a[1])*d[1])/L/L
            if 0<k<1 and math.hypot(a[0]+k*d[0]-q[0],a[1]+k*d[1]-q[1])<.006: T.add(k)
        T=sorted(T); T=[t for n,t in enumerate(T) if n==0 or (t-T[n-1])*L>.006]
        out+=[(s[1],(a[0]+t*d[0],a[1]+t*d[1]),(a[0]+u*d[0],a[1]+u*d[1]),i) for t,u in zip(T,T[1:])]
    return out
def find(R,P):
    """[(넷, 고리에 든 조각들)]. 고리 = 떼어도 끊기지 않는 조각. 같은 자리에 겹친 선도 고리로 나온다"""
    N=collections.defaultdict(list); V=collections.defaultdict(list); res=[]
    for s in R['segs']: N[s[0]].append(s)
    for v in R['vias']: V[v[0]].append((v[1],v[2]))
    for n,S in N.items():
        ids={}; pads=[p for p in P if p.net==n]
        def node(l,p):
            for k,v in enumerate(V[n]):
                if math.hypot(p[0]-v[0],p[1]-v[1])<.06: return ('v',k)
            for k,q in enumerate(pads):
                if l in q.L and abs(p[0]-q.x)<=q.hw+.005 and abs(p[1]-q.y)<=q.hh+.005: return ('p',k)
            for k in ids:
                if k[0]==l and math.hypot(p[0]-k[1],p[1]-k[2])<.008: return k
            ids[(l,*p)]=1; return (l,*p)
        E=[(node(l,a),node(l,b),(l,a,b,i)) for l,a,b,i in pieces(S,V[n])]; E=[e for e in E if e[0]!=e[1]]
        G=collections.defaultdict(list)
        for i,e in enumerate(E): G[e[0]].append((e[1],i)); G[e[1]].append((e[0],i))
        # 다리(떼면 끊기는 조각)가 아닌 것이 고리
        tin={}; low={}; br=set(); t=0
        for r in list(G):
            if r in tin: continue
            tin[r]=low[r]=t; t+=1; st=[(r,-1,iter(G[r]))]
            while st:
                x,pe,it=st[-1]
                for y,i in it:
                    if i==pe: continue
                    if y in tin: low[x]=min(low[x],tin[y])
                    else: tin[y]=low[y]=t; t+=1; st.append((y,i,iter(G[y]))); break
                else:
                    st.pop()
                    if st:
                        z=st[-1][0]; low[z]=min(low[z],low[x])
                        if low[x]>tin[z]: br.add(pe)
        C=[e for i,e in enumerate(E) if i not in br]
        if C: res.append((n,C))
    return res
def bypass(segs,vias,P,net,src,dst,guard):
    """guard 부품의 핀을 지나지 않고 src 부품에서 dst 부품까지 가는 길이 있으면 True(보호 소자를 가지로 단 배선)"""
    S=[s for s in segs if s[0]==net]; V=[(v[1],v[2]) for v in vias if v[0]==net]; pads=[p for p in P if p.net==net]; ids={}; G=collections.defaultdict(set)
    def node(l,p):
        for k,v in enumerate(V):
            if math.hypot(p[0]-v[0],p[1]-v[1])<.06: return ('v',k)
        for q in pads:
            if l in q.L and abs(p[0]-q.x)<=q.hw+.005 and abs(p[1]-q.y)<=q.hh+.005: return ('p',q.ref,q.num)
        for k in ids:
            if k[0]==l and math.hypot(p[0]-k[1],p[1]-k[2])<.008: return k
        ids[(l,*p)]=1; return (l,*p)
    for l,a,b,_ in pieces(S,V): x,y=node(l,a),node(l,b); G[x].add(y); G[y].add(x)
    seen={n for n in G if n[0]=='p' and n[1] in src}; st=list(seen)
    while st:
        for y in G[st.pop()]:
            if y not in seen and not(y[0]=='p' and y[1] in guard): seen.add(y); st.append(y)
    return any(n[0]=='p' and n[1] in dst for n in seen)
def graze(R,P,far=1.5,gap=.1):
    """같은 넷인데 이어지지 않은 채 스치거나 아주 가까이 지나가는 선: [(넷, 층, 무엇, 간격(음수면 겹침), 자리)]. 선을 따라 far 안에서 이어져 있으면 뺀다"""
    import heapq
    N=collections.defaultdict(list); V=collections.defaultdict(list); out=[]
    for s in R['segs']: N[s[0]].append(s)
    for v in R['vias']: V[v[0]].append(v)
    pd=lambda p,a,b:(lambda dx,dy:(lambda k:math.hypot(p[0]-a[0]-k*dx,p[1]-a[1]-k*dy))(max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/((dx*dx+dy*dy) or 1)))))(b[0]-a[0],b[1]-a[1])
    for n,S in N.items():
        pads=[p for p in P if p.net==n]; vs=V[n]; ids=[]; G=collections.defaultdict(list)
        def node(l,p):
            for k,v in enumerate(vs):
                if math.hypot(p[0]-v[1],p[1]-v[2])<.06: return ('v',k)
            for k,q in enumerate(pads):
                if l in q.L and abs(p[0]-q.x)<=q.hw+.005 and abs(p[1]-q.y)<=q.hh+.005: return ('p',k)
            for k in ids:
                if k[0]==l and math.hypot(p[0]-k[1],p[1]-k[2])<.008: return k
            ids.append((l,*p)); return ids[-1]
        E=[(node(l,a),node(l,b),l,a,b,S[i][6]) for l,a,b,i in pieces(S,[(v[1],v[2]) for v in vs])]
        for x,y,l,a,b,w in E: L=math.hypot(a[0]-b[0],a[1]-b[1]); G[x].append((y,L)); G[y].append((x,L))
        def reach(src):
            D={k:0 for k in src}; h=[(0,str(k),k) for k in src]
            while h:
                d,_,k=heapq.heappop(h)
                if d>D[k]: continue
                for y,L in G[k]:
                    if d+L<=far and d+L<D.get(y,99): D[y]=d+L; heapq.heappush(h,(d+L,str(y),y))
            return D
        for k,v in enumerate(vs):
            if any(1 in q.L and abs(v[1]-q.x)<q.hw and abs(v[2]-q.y)<q.hh for q in pads) or any(pd((v[1],v[2]),a,b)<w/2 for x,y,l,a,b,w in E if ('v',k) not in(x,y)): continue   # 패드 안이나 굵은 선 위에 놓인 비아
            D=reach([('v',k)])
            for x,y,l,a,b,w in E:
                if x in D or y in D: continue
                g=pd((v[1],v[2]),a,b)-w/2-v[4]/2
                if g<(0 if n=='GND' else gap): out.append((n,l,'비아-선',round(g,3),(round(v[1],2),round(v[2],2))))
        for i,(x,y,l,a,b,w) in enumerate(E):
            D=None
            for x2,y2,l2,c,d,w2 in E[:i]:
                if l2!=l or max(min(a[0],b[0])-max(c[0],d[0]),min(c[0],d[0])-max(a[0],b[0]),min(a[1],b[1])-max(c[1],d[1]),min(c[1],d[1])-max(a[1],b[1]))>.4: continue
                g=min(pd(a,c,d),pd(b,c,d),pd(c,a,b),pd(d,a,b))-(w+w2)/2
                if -min(w,w2)/2<g<(0 if n=='GND' else gap):   # 폭의 절반 넘게 겹치면 이어진 것으로 본다. GND 의 틈은 동박이 메운다
                    D=D or reach([x,y])
                    if x2 not in D and y2 not in D: out.append((n,l,'선-선',round(g,3),(round((a[0]+b[0])/2,2),round((a[1]+b[1])/2,2))))
    return sorted(set(out),key=lambda t:(round(t[3],3)+0,str(t)))
def power(): return {'GND'}|{z for z,_ in plan.ZONES}|set(plan.SUPPLY)|{q[0] for q in plan.POWER}   # 전원은 전류를 나누려고 일부러 겹치기도 한다
if __name__=='__main__':
    R=json.load(open(sys.argv[1] if len(sys.argv)>1 else rt.B+'routes_board.json')); P=[p for p in rt.load() if p.ref!='MH']; W=power(); F=find(R,P)
    for w,t in((0,'신호 고리'),(1,'전원 고리')):
        L=[(n,C) for n,C in F if (n in W)==bool(w)]; print(t,len(L),'넷')
        for n,C in L:
            q=[p for e in C for p in e[2][1:3]]; print('  ',n,'층',sorted({e[2][0] for e in C}),'조각',len(C),'길이',round(sum(math.hypot(e[2][1][0]-e[2][2][0],e[2][1][1]-e[2][2][1]) for e in C),2),'자리',[round(v,1) for v in(min(a for a,_ in q),min(b for _,b in q),max(a for a,_ in q),max(b for _,b in q))])
    q=graze(R,P); print('이어지지 않고 스치는 같은 넷',len(q)); [print('  ',*x) for x in q[:40]]
