"""gen.py 모델 → pf3 입력 / 결과 합치기 / 배선기와 별개인 검사.  run.py in SEED | run.py out SEED"""
import sys,json,math,collections,os
if os.environ.get('NARROW'): pass
from gen import *
import check as CK
NW=float(os.environ.get('NW','.127')); JC=float(os.environ.get('JC','.127')); TG=os.environ.get('VAR','')+os.environ.get('SH',''); K=[NW/2,.1,.125,.15,.2]; ALL={0,1,2}; LN={1:0,2:2}
WD={'+3V3A':.2,'USB0_VBUS':.15,'VDD_PHY0CAP':.2,'VDD_PHY1CAP':.2,'VDD_OTPCAP':.2,'VDD_PMCCAP':.2}
kl=lambda w:max([0]+[k for k,h in enumerate(K) if h*2<=w+1e-6])
def shapes(P,T,V):
    Q=[]
    for n,x,y,w,h,net,sh in P:
        if sh in('ELLIPSE','OVAL'):
            r=min(w,h)/2; a,b=w/2-r,h/2-r; Q.append(CK.S('pad',net,ALL if n in TPT else {2} if n[:3]=='TP.' else {0},[(x-a,y-b),(x+a,y+b)] if a+b>1e-6 else [(x,y)],r,False,n))
        else: Q.append(CK.S('pad',net,{0},[(x-w/2,y-h/2),(x+w/2,y-h/2),(x+w/2,y+h/2),(x-w/2,y+h/2)],0,True,n))
    for x,y in HOLES: Q.append(CK.S('npth','',ALL,[(x,y)],2.0,False,'MH',2.2))
    for n,l,w,p in T:
        for a,b in zip(p,p[1:]):
            if a!=b: Q.append(CK.S('trk',n,{LN[l]} if l in LN else {l-10},[a,b],w/2,False,'t'))
    for n,x,y in V: Q.append(CK.S('via',n,ALL,[(x,y)],.225,False,'v',.2))
    return Q
def uf(n):
    p=list(range(n))
    def f(i):
        while p[i]!=i: p[i]=p[p[i]]; i=p[i]
        return i
    return p,f
def inzone(p,zz,mg=.3): return CK.inside(p,zz[0]) and not any(CK.inside(p,w) for w in zz[1:]) and min(CK.sd(p,p,w[i-1],w[i]) for w in zz for i in range(len(w)))>mg
TIE={'U1.K6':'U1.N4','U1.K5':'U1.J7'}   # 볼 비아가 전원층의 떨어진 조각에만 닿는 볼: 면 대신 이 볼에 선으로 잇는다
def units(Q):
    par,fd=uf(len(Q)); by=collections.defaultdict(list)
    for i,q in enumerate(Q):
        if q.net: by[q.net].append(i)
    for g in by.values():
        for a in range(len(g)):
            for b in g[a+1:]:
                if Q[g[a]].L&Q[b].L and CK.dist(Q[g[a]],Q[b])<=.001: par[fd(g[a])]=fd(b)
    U=[]
    for n in sorted(by):
        g=collections.defaultdict(list)
        for i in by[n]: g[fd(i)].append(i)
        g=[v for v in g.values() if any(Q[i].k=='pad' for i in v)]; z=next((k for k,(a,_) in enumerate(ZN) if a==n),None)
        if z is None:
            if len(g)>1: g.sort(key=lambda v:(-len(v),Q[v[0]].name[0]=='J')); U.append((n,kl(WD.get(n,.127)),-1,g))
            continue
        on=[v for v in g if any((Q[i].k=='via' or Q[i].name in TPT) and inzone(Q[i].P[0],ZN[z][1]) for i in v)]
        for v in g:
            if v in on: continue
            nm=[Q[i].name for i in v if Q[i].k=='pad']; tie=next((TIE[s] for s in nm if s in TIE),None)
            if tie: U.append((n,0,-1,[v]+[w for w in g if any(Q[i].name==tie for i in w)])); continue
            mn=min(min(q.bb[2]-q.bb[0],q.bb[3]-q.bb[1]) for q in (Q[i] for i in v) if q.k=='pad')
            U.append((n,kl(.127 if nm[0][0]=='J' else .2 if any(s.startswith('U1.') for s in nm) else min(.4,max(.127,mn*.8))),z,[v]+on))
    return U
r=lambda v:repr(round(v,5))
PAIR=lambda q:(q.net[:3]=='PHY' and q.net[-2:] in('_P','_N') and max(p[0] for p in q.P)<40.6) or (q.net[:6]=='USB0_D' and min(p[1] for p in q.P)>37.8)
FRI={p:i for i,p in enumerate(fr)}; WIN=float(os.environ.get('WIN','4.5'))
def write(seed,fn,over=None,wild=False,prev=None):
    P,A=build(seed,over); Q=shapes(P,T,V); U=units(Q); ix={q.name:i for i,q in enumerate(Q) if q.k=='pad'}; pn={A[p]:p for p in fr if A.get(p)}
    if wild:
        for k,(n,w,z,g) in enumerate(U):
            if n in pn:
                h=ix[pn[n]]; g=[v for v in g if v!=[h]]; x=PIN[pn[n]][0]; U[k]=(n,w,-2,g+[[ix[p] for p in fr if p[:2]==pn[n][:2] and abs(PIN[p][0]-x)<=WIN]])
    nets=sorted({q.net for q in Q if q.net}); nid={n:i for i,n in enumerate(nets)}
    L=[f'{X1} {Y1} {X0} {Y0} {29.701 if CEN else 26.301} {19.291 if MID else 20.091} {len(K)} '+' '.join(map(str,K)),str(len(Q)+len(KEEP))]
    for q in Q:
        ly=sum(1<<l for l in q.L); ct=cv=.1523; fl=1; net=nid[q.net] if q.net else -3
        if wild and q.name in FRI: net=-(10+FRI[q.name])
        if q.k=='pad' and q.name[0]!='J' and q.name[:3]!='TP.' and min(q.bb[2]-q.bb[0],q.bb[3]-q.bb[1])>.34: fl=4   # 비아를 패드에 걸치지 않는다
        if q.k=='pad' and q.name[0]=='J': ct=cv=JC+.0003
        if q.k=='pad' and q.name[:3]=='TP.': ct=cv=.1253
        if q.k=='npth': ct=cv=.2; fl=2
        if q.k=='trk':
            fl=0; ct=cv=.1023
            if PAIR(q) or q.net[:4]=='XTAL' and min(p[0] for p in q.P)>52.7: ct=cv=.2
        if q.k=='via': fl=2; ct,cv=.1023,.1013
        L.append(f"{net} {ly} {int(q.poly)} {fl} {r(q.r)} {ct} {cv} {len(q.P)} "+' '.join(f'{r(x)} {r(y)}' for x,y in q.P))
    for n,x0,y0,x1,y1 in KEEP: L.append(f'{nid[n]} 0 1 0 0 0 -0.225 4 {x0} {y0} {x1} {y0} {x1} {y1} {x0} {y1}')
    L.append(str(len(ZN)))
    for n,zz in ZN: L.append(str(len(zz))); L+=[f'{len(z)} '+' '.join(f'{r(x)} {r(y)}' for x,y in z) for z in zz]
    L+=['0',str(len(U))]
    for n,k,z,g in U: L.append(f'{nid[n]} {k} {z} {len(g)} '+' '.join(f'{len(v)} '+' '.join(map(str,v)) for v in g))
    open(fn,'w').write('\n'.join(L)+'\n')
    if prev:
        O=[str(len(prev))]
        for u in prev:
            O.append(f"{int(u['ok'])} {len(u['seg'])} {len(u['via'])}"); O+=[f"{s[0]} {len(s)-1} "+' '.join(f'{x} {y}' for x,y in s[1:]) for s in u['seg']]; O+=[f'{x} {y}' for x,y in u['via']]
        open(fn+'.prev','w').write('\n'.join(O)+'\n')
    json.dump(dict(nets=nets,A=A,units=[u[0] for u in U]),open(fn+'.json','w')); return Q,U
def merge(src,meta):
    d=json.load(open(src)); m=json.load(open(meta)); nets=m['nets']; P,_=build(0,m['A']); T2=list(T); V2=list(V)
    for u in d['units']:
        n=nets[u['net']]; w=K[u['k']]*2
        for s in u['seg']:
            p=[tuple(q) for q in s[1:]]; o=[p[0]]
            for a,b,c in zip(p,p[1:],p[2:]):
                if abs((b[0]-a[0])*(c[1]-b[1])-(b[1]-a[1])*(c[0]-b[0]))>1e-6: o.append(b)
            o.append(p[-1]); T2.append((n,10+s[0],w,o))
        V2+=[(n,x,y) for x,y in u['via']]
    return P,T2,list(dict.fromkeys((n,round(x,3),round(y,3)) for n,x,y in V2)),d
def verify(P,T2,V2):
    from PIL import Image,ImageDraw; from scipy import ndimage as nd
    Q=shapes(P,T2,V2); bad=[]; G=collections.defaultdict(list); par,fd=uf(len(Q)); seen=set()
    for i,q in enumerate(Q):
        for gx in range(int(q.bb[0]-.3),int(q.bb[2]+.3)+1):
            for gy in range(int(q.bb[1]-.3),int(q.bb[3]+.3)+1): G[gx,gy].append(i)
        if q.k in('trk','via') and (q.bb[0]<X0+.29 or q.bb[1]<Y0+.29 or q.bb[2]>X1-.29 or q.bb[3]>Y1-.29): bad.append(('외곽',0,q,q))
    for c in G.values():
        for ii,i in enumerate(c):
            for j in c[ii+1:]:
                if (i,j) in seen: continue
                seen.add((i,j)); a,b=Q[i],Q[j]
                if a.k==b.k=='via' and math.dist(a.P[0],b.P[0])<(.399 if a.net==b.net else .549): bad.append(('구멍',round(math.dist(a.P[0],b.P[0])-.2,3),a,b))
                if not a.L&b.L: continue
                if a.net and a.net==b.net:
                    if CK.dist(a,b)<=.001: par[fd(i)]=fd(j)
                elif not a.k==b.k=='pad':
                    dd=CK.dist(a,b)
                    if dd<(JC-.0001 if any(q.k=='pad' and q.name[0]=='J' for q in(a,b)) else .1249 if any(q.name[:3]=='TP.' for q in(a,b)) else .1519 if 'pad' in(a.k,b.k) or 'npth' in(a.k,b.k) else .1019): bad.append(('간격',round(dd,3),a,b))
    S=int(os.environ.get('RES','40')); W,H=int((X1-X0)*S),int((Y1-Y0)*S); lw=.1016; pc={}   # 면 윤곽 획(0.2)의 반지름. EasyEDA 는 이보다 가는 획을 받아 주지 않는다(파일에서 0.1 로 바꾸면 DRC 간격 오류)
    for nm,n,zz in(('L2/L5','GND',ZN[0][1]),('L4','+3V3',ZN[1][1]),('L4','VDD_SOC',ZN[2][1])):
        im=Image.new('1',(W,H),0); d=ImageDraw.Draw(im); f=lambda p:((p[0]-X0)*S,(p[1]-Y0)*S); d.polygon([f(p) for p in zz[0]],fill=1)
        for w in zz[1:]:
            q=[f(p) for p in w]; d.polygon(q,fill=0); d.line(q+q[:2],fill=0,width=int(2*(.254+lw)*S))
        for q in Q:
            if (q.k in('via','npth') or q.name in TPT) and q.net!=n:
                x,y=f(q.P[0]); rr=((1.1 if q.k=='npth' else q.r)+(.254 if q.k=='npth' else .102)+lw)*S; d.ellipse((x-rr,y-rr,x+rr,y+rr),fill=0)
        a=np.array(im); lab,_=nd.label(a); F={}; pc[nm,n]=a
        for i,q in enumerate(Q):
            if (q.k=='via' or q.name in TPT) and q.net==n:
                x,y=f(q.P[0]); m=S//5; s=lab[max(0,int(y-m)):int(y+m+1),max(0,int(x-m)):int(x+m+1)]; s=s[s>0]
                if len(s): F.setdefault(int(np.bincount(s).argmax()),[]).append(i)
        for v in F.values():
            for i in v[1:]: par[fd(v[0])]=fd(i)
    comp=collections.defaultdict(lambda:collections.defaultdict(list))
    for i,q in enumerate(Q):
        if q.k=='pad' and q.net: comp[q.net][fd(i)].append(q.name)
    return Q,bad,{n:sorted(g.values(),key=len) for n,g in comp.items() if len(g)>1},pc
def show(bad,m=10):
    for k,dd,a,b in bad[:m]: print('  ',k,dd,a.net,a.k,a.name,[round(v,2) for v in a.P[0]],'|',b.net,b.k,b.name,[round(v,2) for v in b.P[0]])
if __name__=='__main__':
    m,s=sys.argv[1:3]
    if m=='wild': Q,U=write(int(s),os.environ.get('OUTD',D)+TG+f'w{s}.txt',wild=True); print('유닛',len(U),'고르는 넷',sum(u[2]==-2 for u in U))
    elif m=='fix':
        d=json.load(open(os.environ.get('OUTD',D)+TG+f'w{s}.out')); mt=json.load(open(os.environ.get('OUTD',D)+TG+f'w{s}.txt.json')); A=dict(mt['A']); wn=[mt['nets'][u['net']] for u in d['units']]; got={}; lost=[]; mv={v:k for k,v in A.items() if k in FRI}
        for n,u in zip(wn,d['units']):
            if n not in mv: continue
            e=[p for g in u['seg'] if g[0]==0 for p in(g[1],g[-1])]; c=[p for p in fr if p not in got and any(math.dist(PIN[p],q)<.06 for q in e)]
            if c: got[c[0]]=n
            else: lost.append(n)
        rest=[p for p in fr if p not in got]
        for n in sorted(lost,key=lambda n:PIN[mv[n]]): p=min(rest,key=lambda p:math.dist(PIN[p],PIN[mv[n]])); rest.remove(p); got[p]=n
        if len(rest): print('남는 핀',len(rest))
        over=dict(A); over.update({p:'' for p in rest}); over.update(got); Q,U=write(int(s),os.environ.get('OUTD',D)+TG+f's{s}.txt',over=over,prev=d['units']); print('겹쳐서 다시 배정',len(lost),'유닛',len(U),len(d['units']))
    elif m=='again':   # result/ 의 핀 배정과 배선에서 출발해 바뀐 자리만 다시 푼다
        R0=os.path.dirname(os.path.abspath(__file__))+'/result/'; d=json.load(open(os.environ.get('FROM',R0+'route.json'))); A=json.load(open(R0+'pins.json'))['A']; P,_=build(0,A)
        PD=[q for q in shapes(P,[],[]) if q.k=='pad' and q.name[0]!='J' and q.name[:3]!='TP.']; near=lambda x,y:any(CK.dist(q,CK.S('via','',ALL,[(x,y)],.225,False,'v',.2))<.0999 for q in PD)
        print('손 비아 중 패드에 걸친 것',[(n,round(x-43.8,2),round(34.29-y,2)) for n,x,y in V if near(x,y)]); NT=json.load(open(R0+'pins.json'))['nets']; DR=set(os.environ.get('DROP','').split())   # DROP: 비우고 새로 풀 넷
        new=[dict(ok=0,seg=[],via=[]) if NT[u['net']] in DR or any(near(x,y) for x,y in u['via']) or any(math.dist((x,y),(45.4,35.89))<.05 and NT[u['net']]=='+3V3' for x,y in u['via']) else u for u in d['units']]; print('비아가 패드에 걸려 새로 풀 유닛',sum(not u['ok'] for u in new))
        fn=os.environ['OUTD']+TG+f's{s}.txt'; Q,U=write(int(s),fn,over=A,prev=[p or dict(ok=0,seg=[],via=[]) for p in new]); print('유닛',len(U),'전에는',len(new)); assert len(U)==len(new)
    elif m=='in': Q,U=write(int(s),os.environ.get('OUTD',D)+TG+f's{s}.txt'); print('형상',len(Q),'유닛',len(U),'면으로',sum(u[2]>=0 for u in U))
    elif m=='hand':
        P,A=build(0); Q,bad,op,_=verify(P,T,V); print('손 배선 위반',len(bad)); show(bad,30)
    else:
        P,T2,V2,d=merge(os.environ.get('OUTD',D)+TG+f's{s}.out',os.environ.get('OUTD',D)+TG+f's{s}.txt.json'); Q,bad,op,_=verify(P,T2,V2)
        print(f'시드 {s}: 못 푼 유닛 {d["left"]} | 비아 {len(V2)} | 위반 {len(bad)} | 열린 넷 {len(op)}',[(n,[g[:2] for g in v[:-1]]) for n,v in list(op.items())[:6]]); show(bad,5)
