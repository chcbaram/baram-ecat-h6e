"""보드에서 읽은 실제 동박(패드 + 선 + 비아 + 부어진 면)만으로 모든 넷의 핀이 통하는지 보고, 전원 넷은 공급 핀에서 각 핀까지 저항과 전압 강하를 구한다.
전원 넷은 비아, 선, 면마다 실제로 흐르는 전류도 구해 한도(IPC-2221, 10도 상승)와 비교한다. 면은 모서리에 몰린 값(폭 0.3 평균)을 폭 1 mm 의 한도와 견주므로 넉넉하게 본 것이다. 걸리면 그 목의 전체 폭으로 다시 계산한다. check.py 와 따로 만든 검사다. 입력: build/poured.json, route_board.json, routes_board.json. python3 route/power.py"""
import sys,os,json,math,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image,ImageDraw,ImageChops
from scipy import ndimage as ni
import scipy.sparse as sp
from scipy.sparse.linalg import splu
from concurrent.futures import ProcessPoolExecutor
import rt,plan,poured as Q
from rt import W2,H2
LY=rt.K.CU; RS={1:.5e-3,2:.5e-3,**{l:1.13e-3 for l in(15,16,17,18)}}   # 시트 저항: 바깥층 35 um, 안쪽층 15.2 um
RV={(i,i+1):t for i,t in enumerate({2:[1.5],4:[.21,1.065,.21],6:[.0994,.55,.1088,.55,.0994]}[len(LY)])}   # 층 사이 두께(mm): 2층 1.6 mm, JLC04161H-7628, JLC06161H-3313
P=[p for p in rt.load() if p.ref!='MH']; R=json.load(open(rt.B+'routes_board.json'))
POUR=collections.defaultdict(list); SPK=collections.defaultdict(list)
for o in Q.D['out']:
    n,l,net=Q.PP[o['pour']][1:4]
    for f in o['fills']:
        if f.get('fill',True):
            g=Q.rings(f['path']); g and POUR[net,l].append(g)
        else: v=[q for q in f['path'] if not isinstance(q,str)]; SPK[net,l].append((Q.TX(v[0]),Q.TY(v[1]),Q.TX(v[-2]),Q.TY(v[-1]),.254))
def grid(net,h):
    k=1/h; W,H=int(2*W2*k)+1,int(2*H2*k)+1; f=lambda x,y:((x+W2)*k,(H2-y)*k); M=[]
    for l in LY:
        im=Image.new('1',(W,H))
        for g in POUR[net,l]:
            o=Image.new('1',(W,H))
            for A in g: t=Image.new('1',(W,H)); ImageDraw.Draw(t).polygon([f(*p) for p in A],fill=1); o=ImageChops.logical_xor(o,t)
            d=ImageDraw.Draw(o)
            for A in g: d.line([f(*p) for p in A+A[:1]],fill=1,width=max(1,round(.2*k)))
            im=ImageChops.logical_or(im,o)
        a=np.array(im); gx=(np.arange(W)+.5)*h-W2; gy=H2-(np.arange(H)+.5)*h
        def cap(x0,y0,x1,y1,w):
            i0,i1=max(0,int((min(x0,x1)-w+W2)*k)-1),int((max(x0,x1)+w+W2)*k)+2; j0,j1=max(0,int((H2-max(y0,y1)-w)*k)-1),int((H2-min(y0,y1)+w)*k)+2
            X,Y=np.meshgrid(gx[i0:i1],gy[j0:j1]); dx,dy=x1-x0,y1-y0; L=dx*dx+dy*dy or 1; t=np.clip(((X-x0)*dx+(Y-y0)*dy)/L,0,1); a[j0:j1,i0:i1]|=np.hypot(X-x0-t*dx,Y-y0-t*dy)<=w
        for s in R['segs']:
            if s[0]==net and s[1]==l: cap(*s[2:6],s[6]/2)
        for s in SPK[net,l]: cap(*s[:4],s[4]/2)
        for v in R['vias']:
            if v[0]==net: cap(v[1],v[2],v[1],v[2],v[4]/2)
        for p in P:
            if p.net==net and l in p.L:
                if p.kind=='oval': w=min(p.hw,p.hh); cap(p.x-(p.hw-w),p.y-(p.hh-w),p.x+(p.hw-w),p.y+(p.hh-w),w)
                else: a[(abs(gy-p.y)<=p.hh)[:,None]&(abs(gx-p.x)<=p.hw)[None]]=1
        M.append(a)
    return np.stack(M)
cell=lambda x,y,h:(min(int((H2-y)/h),int(2*H2/h)),min(int((x+W2)/h),int(2*W2/h)))
def joints(net):   # 층을 잇는 자리: 비아와 관통 패드
    return [(v[1],v[2],v[3]) for v in R['vias'] if v[0]==net]+[(p.x,p.y,p.hole) for p in P if p.net==net and p.hole]
def conn(net,h=.05):
    M=grid(net,h); lab=[]; n=0
    for a in M: b,c=ni.label(a); b[b>0]+=n; n+=c; lab.append(b)
    par=list(range(n+1))
    def fd(i):
        while par[i]!=i: par[i]=par[par[i]]; i=par[i]
        return i
    for x,y,_ in joints(net):
        j,i=cell(x,y,h); q=[b[j,i] for b in lab if b[j,i]]
        for t in q[1:]: par[fd(t)]=fd(q[0])
    g=collections.defaultdict(set)
    for p in P:
        if p.net==net:
            j,i=cell(p.x,p.y,h); q=[lab[LY.index(l)][j,i] for l in p.L]; g[fd(next(t for t in q if t))].add(p.name)
    return net,sorted((sorted(v) for v in g.values()),key=len,reverse=True)
ipc=lambda mm2,inner:(.024 if inner else .048)*10**.44*(mm2/.00064516)**.725   # 단면적(mm2)에 흘릴 수 있는 전류(A), 10도 상승
TH={l:.035 if l in(1,2) else .0152 for l in LY}
def loads(net,pins,src):   # 핀마다 쓰는 전류 {핀 번호: A}
    D=plan.LOAD.get(net)
    if D: return {t:i/sum(q.ref==p.ref for q in pins) for t,p in enumerate(pins) for i in[D.get(p.ref)] if i}
    o=[(t,p) for t,p in enumerate(pins) if p.name not in src and p.ref not in {x.split('.')[0] for x in src}]; kind=lambda *k:[t for t,p in o if p.ref.rstrip('0123456789') in k]
    q=kind('F') or kind('U','Q','L','FB') or [t for t,p in o if p.ref[0]!='C'] or [t for t,_ in o]   # 적지 않았으면: 퓨즈가 있으면 모두 퓨즈로, 아니면 IC·트랜지스터·코일 핀에 고르게
    return {t:plan.SUPPLY[net][1]/len(q) for t in q}
def flow(net,h,M,idx,v,VI,pins,gx,gy):   # 비아, 선, 면에 흐르는 전류와 한도: [(비율, 종류, A 또는 A/mm, 한도, 자리)]
    vi={}
    for x,y,d,a,b,g in VI: vi[x,y,d]=max(vi.get((x,y,d),0),abs(v[a]-v[b])*g)
    out=[(i/ipc(math.pi*d*.018,True),'비아',i,ipc(math.pi*d*.018,True),(round(x,2),round(y,2))) for (x,y,d),i in vi.items()]
    for z,l in enumerate(LY):
        V=np.where(M[z],v[idx[z]],np.nan); m=M[z].astype(float); J=[]
        for ax in(1,0): d=np.nan_to_num(np.diff(V,axis=ax))/RS[l]/h; J.append((np.pad(d,((0,0),(0,1)) if ax else ((0,1),(0,0)))+np.pad(d,((0,0),(1,0)) if ax else ((1,0),(0,0))))/2)
        k=max(3,int(.3/h)|1); f=ni.uniform_filter(m,k)+1e-9; D=np.hypot(*(ni.uniform_filter(j,k)/f for j in J))*m; lim=ipc(TH[l],l not in(1,2))
        for p in pins:
            if l in p.L: D[np.ix_(abs(gy-p.y)<=p.hh+.15,abs(gx-p.x)<=p.hw+.15)]=0
        for x,y,d in joints(net): D[np.ix_(abs(gy-y)<=.3,abs(gx-x)<=.3)]=0
        wide=ni.binary_opening(M[z],np.ones((int(.7/h),)*2)); q=np.where(wide,D,0); j,i=np.unravel_index(q.argmax(),q.shape); out.append((q[j,i]/lim,'면(A/mm)',q[j,i],lim,(l,round(float(gx[i]),2),round(float(gy[j]),2))))
        for s in R['segs']:
            L=math.hypot(s[4]-s[2],s[5]-s[3]) if s[0]==net and s[1]==l else 0
            if L<.3: continue
            ux,uy=(s[4]-s[2])/L,(s[5]-s[3])/L; I=[]
            for t in(.3,.5,.7):   # 선을 가로질러 더한 전류
                c=[cell(s[2]+ux*L*t-uy*o,s[3]+uy*L*t+ux*o,h) for o in np.linspace(-s[6]/2+h/2,s[6]/2-h/2,max(3,round(s[6]/h)))]; I.append(abs(np.mean([J[0][q]*ux-J[1][q]*uy for q in c]))*s[6])
            if any(abs(s[2]+ux*L/2-p.x)<p.hw and abs(s[3]+uy*L/2-p.y)<p.hh for p in pins): continue
            c=ipc(s[6]*TH[l],l not in(1,2)); out.append((np.median(I)/c,'선',np.median(I),c,(l,round((s[2]+s[4])/2,2),round((s[3]+s[5])/2,2),'폭',s[6])))
    return sorted(out,key=lambda t:-t[0])
def solve(a):
    net,src,h=a; M=grid(net,h); idx=-np.ones(M.shape,int); n=int(M.sum()); idx[M]=np.arange(n); I,J,G=[],[],[]; VI=[]
    def add(a,b,g): I.append(a); J.append(b); G.append(np.broadcast_to(g,a.shape))
    for z,l in enumerate(LY):
        A=idx[z]
        for a,b in((A[:,:-1],A[:,1:]),(A[:-1],A[1:])): m=(a>=0)&(b>=0); add(a[m],b[m],1/RS[l])
    for x,y,d in joints(net):
        j,i=cell(x,y,h)
        zs=[z for z in range(len(LY)) if M[z,j,i]]
        for z0,z1 in zip(zs,zs[1:]): r=1.72e-5*sum(RV[q,q+1] for q in range(z0,z1))/(math.pi*d*.018); add(np.array([idx[z0,j,i]]),np.array([idx[z1,j,i]]),1/r); VI.append((x,y,d,idx[z0,j,i],idx[z1,j,i],1/r))
    pins=[p for p in P if p.net==net]; N=n+len(pins)
    gy=H2-(np.arange(M.shape[1])+.5)*h; gx=(np.arange(M.shape[2])+.5)*h-W2
    for t,p in enumerate(pins):
        for l in p.L: z=LY.index(l); q=idx[z][np.ix_(abs(gy-p.y)<=p.hh*.9,abs(gx-p.x)<=p.hw*.9)].ravel(); q=q[q>=0]; add(q,np.full(q.shape,n+t),1e5)
    I,J,G=map(np.concatenate,(I,J,G)); L=sp.coo_matrix((np.r_[-G,-G],(np.r_[I,J],np.r_[J,I])),(N,N)).tocsr()
    c,lb=sp.csgraph.connected_components(L); s=[n+t for t,p in enumerate(pins) if p.name in src]; keep=np.flatnonzero(lb==lb[s[0]]); pos=-np.ones(N,int); pos[keep]=np.arange(len(keep)); K=L[keep][:,keep]
    K=K-sp.diags(np.asarray(K.sum(1)).ravel()); K=K.tolil(); 
    for q in s: K[pos[q],pos[q]]+=1e9
    F=splu(K.tocsc(),permc_spec='MMD_AT_PLUS_A',options=dict(SymmetricMode=True)); out={}
    for t,p in enumerate(pins):
        if n+t in s: continue
        if pos[n+t]<0: out[p.name]=None; continue
        b=np.zeros(len(keep)); b[pos[n+t]]=1; out[p.name]=F.solve(b)[pos[n+t]]*1e3
    b=np.zeros(len(keep))
    for t,i in loads(net,pins,src).items():
        if pos[n+t]>=0: b[pos[n+t]]+=i
    v=np.full(N,np.nan); v[keep]=F.solve(b); VI=[q for q in VI if pos[q[3]]>=0 and pos[q[4]]>=0]
    return net,out,flow(net,h,M,idx,np.nan_to_num(v[:n]),VI,pins,gx,gy)
PW=plan.SUPPLY   # 넷: (공급 핀, 전류 A). 전류는 칩 규격 한도나 넉넉한 어림값
if __name__=='__main__':
    nets=sorted({p.net for p in P if p.net and sum(q.net==p.net for q in P)>1},key=lambda n:-len(POUR[n,1]))
    with ProcessPoolExecutor(8) as ex:
        c=ex.map(conn,nets); r=ex.map(solve,[(n,s,.05 if n not in plan.WIDE|{'VBUS'} else .08) for n,(s,_) in PW.items()])
        bad=[(n,g) for n,g in c if len(g)>1]; print('넷',len(nets),'핀',sum(p.net in set(nets) for p in P),'동박으로 끊긴 넷',len(bad)); [print('  ',n,g[1:]) for n,g in bad]
        print('전원 넷: 공급 핀 -> 가장 먼 핀 저항(mOhm), 전류(A)에서 전압 강하(mV)')
        fl=[]
        for n,o,q in r:
            fl.append((n,q))
            i=PW[n][1]; w=sorted(((v if v is not None else 9e9,k) for k,v in o.items()),reverse=True); print(f"  {n:9s} {'+'.join(PW[n][0]):18s} {i:5.2f} A  최대 {w[0][0]:6.1f} mOhm -> {w[0][0]*i:6.1f} mV ({w[0][1]})  IC:",' '.join(f'{k} {v:.0f}' for v,k in w if k[0] in 'UKQLFX')[:150])
        print('전류가 몰리는 곳: 넷마다 비아, 선, 면에서 한도에 가장 가까운 것(전류 / 한도, 10도 상승). (가정)은 plan.LOAD 를 적지 않아 고르게 나눈 것')
        for n,q in fl: print(f'  {n:9s}'+('' if n in plan.LOAD else '(가정)'),' | '.join(f'{k} {t[2]:.2f}/{t[3]:.2f} {t[4]}' for k in('비아','선','면(A/mm)') for t in[next((t for t in q if t[1]==k and t[2]>.005),None)] if t))
        o=[(n,*t) for n,q in fl for t in q if t[0]>.8]; print('전류 한도의 80%를 넘는 곳',len(o)); [print('  ',n,k,f'{i:.2f} / {c:.2f}',at) for n,_,k,i,c,at in o[:40]]
