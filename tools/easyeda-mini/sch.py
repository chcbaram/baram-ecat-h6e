import json,os,re
import board as K
B=os.path.dirname(os.path.abspath(__file__)); OUT=B+'/build'
GEO={k:[tuple(p) for p in v] for k,v in json.load(open(B+'/geo.json')).items()}   # 심볼 핀 좌표 (EasyEDA 에서 읽은 것)
IDS=K.IDS
R10K,R1K,R33,R5K1,R2K2,R3K3,R150,R0,R200K,R4K7,R12K='C25744 C11702 C25105 C25905 C25879 C25890 C25082 C17168 C25764 C25900 C25752'.split()
R330,R22K,R100K,R1M,R120='C25104 C25768 C25741 C26083 C22787'.split(); C1N2KV='C9196'; LEDG,LEDR='C965804','C2286'   # LED 는 0603: 녹색(Extended), 빨강(Basic)
C100N,C1U,C2U2,C4U7,C10U,C22U,C15U='C307331 C52923 C12530 C23733 C19702 C45783 C445715'.split()
C12P,C33P,C470P,C4N7,C10N,C220N,C47P='C1547 C1562 C106211 C1518204 C15195 C326590 C141441'.split()                 # C47P: 47 µF 폴리머(1번이 +)
FB,LQ,LF,DS='C1002 C48427 C96804 C32150'.split(); SWS='C139797'   # SWS: 리셋·부트 버튼 SKRPACE010(JTAG 보드와 같은 것)
def rot(x,y,r,m):
    x,y={0:(x,y),90:(-y,x),180:(-x,-y),270:(y,-x)}[r]
    return (-x if m else x),y
_n={}
def nref(k):
    _n[k]=_n.get(k,0)+1; return f'{k}{_n[k]}'
class Comp:
    def __init__(s,pg,lcsc,ref,x,y,r=0,m=False,pins=None):
        s.pg,s.lcsc,s.ref,s.x,s.y,s.r,s.m=pg,lcsc,(ref if ref[-1].isdigit() else nref(ref)),x,y,r,m
        s.pins={}
        for n,nm,px,py in (pins or GEO[lcsc]):
            a,b=rot(px,py,r,m); s.pins[n]=(x+a,y+b,nm)
    def __call__(s,n): 
        n=str(n)
        if n in s.pins: return s.pins[n][:2]
        c=[v[:2] for v in s.pins.values() if v[2]==n]; assert len(c)==1,(s.ref,n,c); return c[0]
def label(P,at=None):
    """넷 이름의 자리 (x,y,회전). EasyEDA 는 가장 긴 토막 위, 선 전체의 가운데에 놓는다"""
    T=list(zip(P,P[1:])); a,b=max(T,key=lambda t:abs(t[0][0]-t[1][0])+abs(t[0][1]-t[1][1]))
    if at:
        k=[(p,q) for p,q in T if min(p[0],q[0])<=at[0]<=max(p[0],q[0]) and min(p[1],q[1])<=at[1]<=max(p[1],q[1])]; assert k,('넷 이름 자리가 선 위가 아님',at,P); return (*at,0 if k[0][0][1]==k[0][1][1] else 90)
    m=lambda i:(min(p[i] for p in P)+max(p[i] for p in P))/2
    return (m(0),a[1],0) if a[1]==b[1] else (a[0],m(1),90)
class Page:
    all=[]
    def __init__(s,name,uuid): s.name,s.uuid=name,uuid; s.c=[];s.w=[];s.f=[];s.p=[];s.n=[];s.t=[];s.l=[];Page.all.append(s)
    def comp(s,*a,**k): c=Comp(s,*a,**k); s.c.append(c); return c
    def wire(s,*pts,net='',at=None):
        """net: 선 위에 적는 넷 이름. at=(x,y): 그 글자의 왼쪽 끝(세로 선은 아래쪽 끝) 자리. 없으면 EasyEDA 가 정하는 자리"""
        P=[pts[0]]
        for q in pts[1:]:
            if q==P[-1]: continue
            assert q[0]==P[-1][0] or q[1]==P[-1][1],('diag',s.name,P[-1],q); P.append(q)
        if len(P)>1: s.w.append((P,net))
        if net: s.l.append((net,*label(P,at),bool(at)))
    def pwr(s,net,x,y,r=0): s.f.append(('Power',net,x,y,r))
    def gnd(s,x,y,r=0,net='GND'): s.f.append(('Ground',net,x,y,r))
    def port(s,net,x,y,side): s.p.append((net,x,y,side))
    def nc(s,c,*pins):
        for n in pins:
            q=c(n); s.n.append((c.ref,next(k for k,v in c.pins.items() if v[:2]==q),*q))
    def text(s,x,y,t,size=12): s.t.append((x,y,t,size))
    # helpers
    def stub(s,pt,net,side,l=40):
        d=-l if side=='L' else l; s.wire(pt,(pt[0]+d,pt[1])); s.port(net,pt[0]+d,pt[1],side)
    def rail(s,y,xs):
        xs=sorted(set(xs))
        for a,b in zip(xs,xs[1:]): s.wire((a,y),(b,y))
    def put(s,lcsc,ref,x,y,a,vert,**k):
        """2핀 부품을 핀 a 가 (x,y) 에 오도록 놓는다. vert: a 가 위인 세로, 아니면 a 가 왼쪽인 가로. 심볼마다 원점·방향이 달라도 된다"""
        g={p[0]:p[2:4] for p in GEO[lcsc]}; o=next(n for n in g if n!=a)
        for r in(0,90,180,270):
            p,q=rot(*g[a],r,False),rot(*g[o],r,False)
            if (p[0]==q[0] and p[1]>q[1]) if vert else (p[1]==q[1] and p[0]<q[0]): break
        else: raise AssertionError((lcsc,ref))
        c=s.comp(lcsc,ref,x-p[0],y-p[1],r); c.o=c(o)
        if k.get('nobom'): c.nobom=True
        return c
    def V(s,lcsc,ref,x,y,a='1',**k): return s.put(lcsc,ref,x,y,a,True,**k)
    def H(s,lcsc,ref,x,y,a='1',**k): return s.put(lcsc,ref,x,y,a,False,**k)
    def cg(s,lcsc,ref,x,y,gy,a='1',**k):
        """세로로 놓고 아래쪽을 GND(gy) 로"""
        c=s.V(lcsc,ref,x,y,a,**k); s.wire(c.o,(x,gy)); s.gnd(x,gy); return c
    def dec(s,v,x,y,parts,step=50,gy=None):
        """전원 레일 + GND 로 가는 부품 열. parts=[(lcsc,ref[,위쪽 핀]),...]"""
        gy=y-60 if gy is None else gy; xs=[x+i*step for i in range(len(parts))]
        if v: s.pwr(v,xs[0],y+20); s.wire((xs[0],y+20),(xs[0],y))
        s.rail(y,xs)
        for q,p in zip(xs,parts): s.cg(p[0],p[1],q,y,gy,*p[2:])
    def node(s,lcsc,ref,x,y,net,side='R',gy=None,l=20,**k):
        """넷 포트가 붙은 노드(x,y)에서 부품을 거쳐 GND 로"""
        s.cg(lcsc,ref,x,y,y-60 if gy is None else gy,**k); s.stub((x,y),net,side,l)
    def up(s,lcsc,ref,x,y,net,v,side='R',l=20,**k):
        """풀업: 위 전원, 아래 노드(x,y)에 넷 포트"""
        c=s.V(lcsc,ref,x,y+40,**k); s.pwr(v,x,y+60); s.wire((x,y+60),c('1')); s.wire(c.o,(x,y)); s.stub((x,y),net,side,l)
    def busv(s,pts,x,end=None):
        """여러 점을 세로선 x 에 모은다"""
        for p in pts: s.wire(p,(x,p[1]))
        ys=sorted({p[1] for p in pts}|({end} if end is not None else set()))
        for a,b in zip(ys,ys[1:]): s.wire((x,a),(x,b))
# ---- connectivity from coordinates
def netlist(pages=None):
    pages=pages or Page.all; par={}
    def f(a):
        par.setdefault(a,a)
        while par[a]!=a: par[a]=par[par[a]];a=par[a]
        return a
    def u(a,b): par[f(a)]=f(b)
    names={}; pins=[]; err=[]
    for pg in pages:
        segs=[]; verts=set()
        for P,net in pg.w:
            for a,b in zip(P,P[1:]): segs.append((a,b)); u((pg.name,)+a,(pg.name,)+b)
            verts|={P[0],P[-1]}
            if net: names.setdefault((pg.name,)+P[0],set()).add(net)
        pts={}
        for c in pg.c:
            for n,(x,y,nm) in c.pins.items(): pts.setdefault((x,y),[]).append((c.ref,n)); pins.append((c.ref,n,(pg.name,x,y)))
        for t,net,x,y,r in pg.f: names.setdefault((pg.name,x,y),set()).add(net); pts.setdefault((x,y),[]).append(net)
        for net,x,y,sd in pg.p: names.setdefault((pg.name,x,y),set()).add(net); pts.setdefault((x,y),[]).append(net)
        ends=set(pts)|verts
        for (a,b) in segs:
            for q in ends:
                if q in(a,b): continue
                on=(a[0]==b[0]==q[0] and min(a[1],b[1])<q[1]<max(a[1],b[1])) or (a[1]==b[1]==q[1] and min(a[0],b[0])<q[0]<max(a[0],b[0]))
                if on: err.append((pg.name,'point on mid-segment',q,pts.get(q),a,b)); u((pg.name,)+q,(pg.name,)+a)
        allp=set(p for s_ in segs for p in s_)
        for q,v in pts.items():
            if q not in allp and len(v)==1 and not any((x,y)==q for _,_,x,y in pg.n): err.append((pg.name,'floating',q,v))
        deg={}
        for a,b in segs: 
            for q in(a,b): deg[q]=deg.get(q,0)+1
        for q,d in deg.items():
            if d==1 and q not in pts: err.append((pg.name,'dangling wire',q))
        for ref,n,x,y in pg.n:
            if (x,y) in allp: err.append((pg.name,'nc but wired',ref,n))
        # bbox overlap
        for t,net,x,y,r in pg.f:
            if not(10<x<1645 and 10<y<1150) or (x>930 and y<200): err.append((pg.name,'outside',net,x,y))
        for net,x,y,sd in pg.p:
            e=x-45-5*len(net) if sd=='L' else x+45+5*len(net)   # 글자는 포트에서 45 떨어져 시작
            if not 12<e<1643: err.append((pg.name,'port text outside',net,x,y,e))
    root={}
    for k,v in names.items(): root.setdefault(f(k),set()).update(v)
    out={}; 
    for r,v in root.items():
        if len(v)>1: err.append(('SHORT',v,r))
    alias={}
    nets={};anon=0
    for ref,n,k in pins:
        r=f(k); nm=sorted(root[r])[0] if r in root else None
        nets.setdefault(nm if nm else ('$',r),[]).append((ref,n))
    return nets,err
def dump(pg,path):
    json.dump(dict(name=pg.name,uuid=pg.uuid,comps=[dict(lcsc=c.lcsc,ref=c.ref,x=c.x,y=c.y,r=c.r,m=c.m,nobom=getattr(c,'nobom',False),pins={k:v[:2] for k,v in c.pins.items()}) for c in pg.c ],
      wires=[dict(p=[z for q in P for z in q],net=n) for P,n in pg.w],flags=pg.f,ports=pg.p,nc=pg.n,texts=pg.t,labels=[l[:4] for l in pg.l if l[4]]),open(path,'w'),ensure_ascii=False)
