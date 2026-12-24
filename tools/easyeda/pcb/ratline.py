"""배선 난이도 추정: 신호 넷을 최단 연결(MST) 직선으로 잇고 교차 수와 길이를 센다. 전원/GND 는 평면으로 가므로 뺀다.
사용: python3 ratline.py            현재 place.py 배치의 교차 수
      python3 ratline.py assign     확장 헤더 IO 배정 계산 (이웃 핀 PX2k/PX2k+1 을 같은 열에 두고 교차 최소) -> build/ext_assign.json"""
import re,sys,json,math,random,collections
from place import *
sys.path.insert(0,R); import doc6
PWR=re.compile(r'GND|\+|VDD_|SHIELD|.*VBUS$|\$')
BALL2PIN={b:p for p,b in doc6.BALL.items()}
def pads():
    N=collections.defaultdict(list)
    for r in pos:
        for n,x,y,w,h,net,_ in geom(r)[1]:
            if r=='U1' and n in BALL2PIN and BALL2PIN[n] in doc6.SIG: net=doc6.SIG[BALL2PIN[n]]   # 문서의 최신 배정을 쓴다
            if net and not PWR.match(net): N[net].append((Y1-y,E-x,r))     # 가로 화면 mm
    return N
def mst(P):
    done=[P[0]]; rest=P[1:]; L=[]
    while rest:
        d,a,b=min((math.dist(a[:2],b[:2]),a,b) for a in done for b in rest); L.append((a,b)); done.append(b); rest.remove(b)
    return L
def cross(s,t):
    a,b=s; c,d=t; o=lambda p,q,r:(q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
    return o(a,b,c)*o(a,b,d)<0 and o(c,d,a)*o(c,d,b)<0
def report():
    S=[(n,s) for n,P in pads().items() for s in mst(P)]; X=collections.Counter(); tot=0
    g=lambda n:re.sub(r'(EXT_[LR]).*',r'\1',n)
    for i,(n,s) in enumerate(S):
        for m,t in S[:i]:
            if n!=m and cross(s,t): tot+=1; X[tuple(sorted((g(n),g(m))))]+=1
    per=collections.Counter()
    for (a,b),v in X.items():
        per[a]+=v
        if a!=b: per[b]+=v
    print('교차',tot,'길이 mm',round(sum(math.dist(a[:2],b[:2]) for _,(a,b) in S)),'헤더끼리',X[('EXT_L','EXT_L')],X[('EXT_R','EXT_R')]); print(per.most_common(24)); return tot
def assign(side,pair=True):
    H='CN10' if side=='L' else 'CN11'; hp={int(n):(Y1-y,E-x) for n,x,y,*_ in geom(H)[1]}
    ub={n:(Y1-y,E-x) for n,x,y,*_ in geom('U1')[1]}
    pins=sorted(p for p,s in doc6.SIG.items() if s.startswith('EXT_'+side))
    B={p:ub[doc6.BALL[p]] for p in pins}
    odd=[]; prs=[]
    for p in pins:
        q=p[:2]+f'{int(p[2:])^1:02d}'
        if q in pins:
            if p<q: prs.append((p,q))
        else: odd.append(p)
    prs+=list(zip(odd[0::2],odd[1::2])); assert len(prs)==17
    best=None; rnd=random.Random(1)
    def cost(o):
        L=[]
        for k,(a,b) in enumerate(o): L+=[(B[a],hp[5+2*k]),(B[b],hp[6+2*k])]
        return sum(cross(L[i],L[j]) for i in range(34) for j in range(i))+.02*sum(math.dist(*l) for l in L)
    if not pair:
        o=sorted(pins,key=lambda p:B[p]); prs=list(zip(o[0::2],o[1::2]))
    for t in range(4):
        cur=sorted(prs,key=lambda q:B[q[0]][0]+B[q[1]][0]) if t==0 else rnd.sample(prs,17); c=cost(cur); T=8.
        while T>.05:
            for _ in range(60):
                n=list(cur); i,j=rnd.randrange(17),rnd.randrange(17)
                if not pair and rnd.random()<.6:
                    f=[x for q in n for x in q]; i,j=rnd.randrange(34),rnd.randrange(34); f[i],f[j]=f[j],f[i]; n=list(zip(f[0::2],f[1::2]))
                elif i==j: n[i]=n[i][::-1]
                elif rnd.random()<.5: n[i],n[j]=n[j],n[i]
                else: n.insert(j,n.pop(i))
                d=cost(n)
                if d<c or rnd.random()<math.exp((c-d)/T): cur,c=n,d
                if best is None or c<best[0]: best=(c,list(cur))
            T*=.93
    return best
if __name__=='__main__':
    if len(sys.argv)>1:
        out_={}
        for s in 'LR':
            for pr in((True,False) if 'both' in sys.argv else (True,)):
                c,o=assign(s,pr); L=[]; print(s,'짝 유지' if pr else '자유',round(c,1),' '.join('/'.join(q) for q in o))
                if pr: out_.update({f'EXT_{s}{2*k+i:02d}':p for k,q in enumerate(o) for i,p in enumerate(q)})
        json.dump(out_,open(B+'ext_assign.json','w'))
    else: report()
