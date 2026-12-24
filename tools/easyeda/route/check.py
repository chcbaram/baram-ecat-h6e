"""배선 자체 검사: 간격, 연결, 외곽. EasyEDA DRC 규칙값과 같은 기준. python3 route/check.py <routes.json> [-v]"""
import json,math,sys,os,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import model; from zones import ZONES
m=.0254
def sd(a,b,c,d):      # 선분 사이 거리
    def pt(p,a,b):
        dx,dy=b[0]-a[0],b[1]-a[1]; L=dx*dx+dy*dy; k=0 if L==0 else max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/L)); return math.hypot(p[0]-a[0]-k*dx,p[1]-a[1]-k*dy)
    o=lambda p,q,r:(q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
    if o(a,b,c)*o(a,b,d)<0 and o(c,d,a)*o(c,d,b)<0: return 0
    return min(pt(a,c,d),pt(b,c,d),pt(c,a,b),pt(d,a,b))
def inside(p,P):
    r=False
    for i in range(len(P)):
        (x0,y0),(x1,y1)=P[i-1],P[i]
        if (y0>p[1])!=(y1>p[1]) and p[0]<(x1-x0)*(p[1]-y0)/(y1-y0)+x0: r=not r
    return r
class S:   # 형상: 점들 + 반지름, 다각형 여부
    def __init__(s,kind,net,L,P,r,poly=False,name='',hole=0): s.k,s.net,s.L,s.P,s.r,s.poly,s.name,s.hole=kind,net,L,P,r,poly,name,hole; xs=[p[0] for p in P]; ys=[p[1] for p in P]; s.bb=(min(xs)-r,min(ys)-r,max(xs)+r,max(ys)+r)
def dist(a,b):
    if a.poly and inside(b.P[0],a.P) or b.poly and inside(a.P[0],b.P): return -1
    E=lambda s:[(s.P[i-1],s.P[i]) for i in range(len(s.P))] if s.poly else list(zip(s.P,s.P[1:])) or [(s.P[0],s.P[0])]
    return min(sd(*e,*f) for e in E(a) for f in E(b))-a.r-b.r
mid=lambda q:(sum(p[0] for p in q.P)/len(q.P),sum(p[1] for p in q.P)/len(q.P))
def shapes(M,R):
    Q=[]
    for p in M['pads']:
        a=math.radians(p['rot']); w,h=p['w']*m/2,p['h']*m/2; x,y=p['x']*m,-p['y']*m; f=lambda u,v:(x+u*math.cos(a)-v*math.sin(a),y-(u*math.sin(a)+v*math.cos(a)))
        L={1,2,15,16} if p['hole'] else {p['layer']}; nm=p['comp']+'.'+p['num']; hd=p['hole']['w']*m if p['hole'] else 0
        if p.get('poly'): Q.append(S('pad',p['net'],L,[(u*m,-v*m) for u,v in p['poly']],0,True,nm,hd))
        elif p['shape']=='RECT': Q.append(S('pad',p['net'],L,[f(-w,-h),f(w,-h),f(w,h),f(-w,h)],0,True,nm,hd))
        else: r=min(w,h); Q.append(S('pad',p['net'],L,[f(-(w-r),-(h-r)),f(w-r,h-r)] if abs(w-h)>1e-6 else [(x,y)],r,False,nm,hd))
    for c in M['cutouts']:
        xs=[u*m for u,_ in c]; ys=[-v*m for _,v in c]; Q.append(S('npth','',{1,2,15,16},[((min(xs)+max(xs))/2,(min(ys)+max(ys))/2)],(max(xs)-min(xs))/2,False,'NPTH',max(xs)-min(xs)))
    for s in R['segs']: Q.append(S('trk',s['net'],{s['layer']},[(s['x1']*m,-s['y1']*m),(s['x2']*m,-s['y2']*m)],s['w']*m/2,False,'t')); Q[-1].u=s.get('u')
    for s in R['vias']: Q.append(S('via',s['net'],{1,2,15,16},[(s['x']*m,-s['y']*m)],s['d']*m/2,False,'v',s['h']*m)); Q[-1].u=s.get('u')
    return Q
CL=lambda a,b:.2995 if 'npth' in(a.k,b.k) else .1519 if 'pad' in(a.k,b.k) else .1019
def run(R,verbose=False,M=None):
    M=M or model.build(); Q=shapes(M,R); G=collections.defaultdict(list); bad=[]
    for i,q in enumerate(Q):
        for gx in range(int(q.bb[0]//2),int(q.bb[2]//2)+1):
            for gy in range(int(q.bb[1]//2),int(q.bb[3]//2)+1): G[gx,gy].append(i)
    par=list(range(len(Q)))
    def fd(i):
        while par[i]!=i: par[i]=par[par[i]]; i=par[i]
        return i
    seen=set()
    for c in G.values():
        for ii,i in enumerate(c):
            for j in c[ii+1:]:
                if (i,j) in seen: continue
                seen.add((i,j)); a,b=Q[i],Q[j]
                if a.hole and b.hole and (a.k,b.k)!=('pad','pad'):
                    h=math.dist(mid(a),mid(b))-a.hole/2-b.hole/2
                    if h<.449: bad.append(('구멍간격',round(h,3),a,b))
                if not a.L&b.L: continue
                if a.bb[0]-b.bb[2]>.3 or b.bb[0]-a.bb[2]>.3 or a.bb[1]-b.bb[3]>.3 or b.bb[1]-a.bb[3]>.3: continue
                d=dist(a,b)
                if a.net and a.net==b.net:
                    if d<=.001: par[fd(i)]=fd(j)
                elif not(a.k==b.k=='pad') and 'npth' not in(a.k,b.k) or 'npth' in(a.k,b.k) and 'pad' not in(a.k,b.k):
                    if d<CL(a,b): bad.append(('간격',round(d,3),a,b))
    for q in Q:
        if q.k in('trk','via') and (q.bb[0]<.29 or q.bb[1]<.29 or q.bb[2]>89.71 or q.bb[3]>68.29): bad.append(('외곽',0,q,q))
    # 내층 구역 연결
    for l,n,z in ZONES:
        inner=[w for L,k,w in ZONES if L==l and w is not z and n=='+3V3']; first=None
        for i,q in enumerate(Q):
            if q.net==n and l in q.L and q.k!='trk' and inside(q.P[0],z) and not any(inside(q.P[0],w) for w in inner):
                if first is None: first=i
                par[fd(i)]=fd(first)
    comp=collections.defaultdict(lambda:collections.defaultdict(list))
    for i,q in enumerate(Q):
        if q.net and q.k=='pad': comp[q.net][fd(i)].append(q.name)
    op={n:list(g.values()) for n,g in comp.items() if len(g)>1}
    # 넷에 붙지 않은 조각
    root={fd(i) for i,q in enumerate(Q) if q.k=='pad'}; loose=[q for i,q in enumerate(Q) if q.k in('trk','via') and fd(i) not in root]
    if verbose:
        for k,d,a,b in bad[:40]: print(k,d,a.net or '-',a.k,a.name,tuple(round(v,2) for v in a.P[0]),'|',b.net or '-',b.k,b.name,tuple(round(v,2) for v in b.P[0]),sorted(a.L&b.L)[:1])
    return bad,op,loose
if __name__=='__main__':
    R=json.load(open(sys.argv[1])); bad,op,loose=run(R,True); print('선',len(R['segs']),'비아',len(R['vias']),'위반',len(bad),'열린 넷',len(op),'떠 있는 조각',len(loose),[ (q.net,q.k,tuple(round(v,2) for v in q.P[0])) for q in loose[:6]])
    if '-v' in sys.argv: [print(' ',n,[g[:4] for g in v][:4]) for n,v in op.items()]
