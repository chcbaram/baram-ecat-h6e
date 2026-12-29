"""거버를 따로 그려(0.02 mm) 보드와 대조한다: 동박만으로 넷 연결과 단락, 구멍 수, 외곽, 솔더마스크, 페이스트, 실크. 층 그림도 만든다.
python3 pcb/gerber_check.py <거버 zip> [그림 폴더]. 먼저 route/export.js 로 보드를 읽어 둔다"""
import sys,os,re,math,zipfile,collections
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(H,'../route'))
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as ni
from concurrent.futures import ProcessPoolExecutor
import rt; K_=rt.K
K=50; W2,H2=rt.W2,rt.H2; W,HH=int(2*W2*K)+20*2,int(2*H2*K)+20*2; PX=lambda x,y:(x*K+20,-y*K+20)   # 거버 원점은 보드 왼쪽 위
def macro(body,args):   # 원(1), 선(20), 네모(21), 다각형(4)만 쓴다
    val={f'${i+1}':a for i,a in enumerate(args)}; ev=lambda s:float(eval(re.sub(r'\$\d+',lambda m:repr(val[m[0]]),s).replace('x','*').replace('X','*'))); out=[]
    for l in body:
        l=l.strip()
        if not l or l[0]=='0': continue
        if re.match(r'\$\d+=',l): k,v=l.split('='); val[k]=ev(v); continue
        q=l.split(','); c=int(q[0]); v=[ev(z) for z in q[1:]]
        rot=lambda x,y,a:(x*math.cos(a)-y*math.sin(a),x*math.sin(a)+y*math.cos(a))
        if c==1: out.append(('c',v[1]/2,*rot(v[2],v[3],math.radians(v[4]) if len(v)>4 else 0)))
        elif c==4: n=int(v[1]); a=math.radians(v[2*n+4]) if len(v)>2*n+4 else 0; out.append(('p',[rot(v[2+2*i],v[3+2*i],a) for i in range(n+1)]))
        elif c==20: w,x0,y0,x1,y1=v[1:6]; a=math.radians(v[6]); L=math.hypot(x1-x0,y1-y0) or 1; nx,ny=-(y1-y0)/L*w/2,(x1-x0)/L*w/2; out.append(('p',[rot(*p,a) for p in((x0+nx,y0+ny),(x1+nx,y1+ny),(x1-nx,y1-ny),(x0-nx,y0-ny))]))
        elif c==21: w,h,cx,cy=v[1:5]; a=math.radians(v[5]); out.append(('p',[rot(cx+i*w/2,cy+j*h/2,a) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]))
        else: raise SystemExit(f'모르는 매크로 {l}')
    return out
def render(t):
    im=Image.new('1',(W,HH)); d=ImageDraw.Draw(im); M={}; A={}
    for m in re.finditer(r'%AM([^*]+)\*(.*?)%',t,re.S): M[m[1]]=[x for x in m[2].replace('\n','').split('*')]
    for m in re.finditer(r'%ADD(\d+)([^,*]+),?([^*]*)\*%',t):
        a=[float(v) for v in m[3].split('X') if v]; A[int(m[1])]=(m[2],a) if m[2] in 'CROP' else ('M',macro(M[m[2]],a))
    assert 'FSLAX45Y45' in t and 'MOMM' in t and '%LPC' not in t
    def circ(x,y,r): px,py=PX(x,y); r*=K; d.ellipse((px-r,py-r,px+r,py+r),fill=1)
    def cap(x0,y0,x1,y1,r):
        circ(x0,y0,r); circ(x1,y1,r); L=math.hypot(x1-x0,y1-y0)
        if L>1e-9: nx,ny=-(y1-y0)/L*r,(x1-x0)/L*r; d.polygon([PX(*p) for p in((x0+nx,y0+ny),(x1+nx,y1+ny),(x1-nx,y1-ny),(x0-nx,y0-ny))],fill=1)
    def flash(x,y):
        k,a=A[ap]
        if k=='C': circ(x,y,a[0]/2)
        elif k=='R': d.rectangle((*PX(x-a[0]/2,y+a[1]/2),*PX(x+a[0]/2,y-a[1]/2)),fill=1)
        elif k=='O': r=min(a)/2; dx,dy=a[0]/2-r,a[1]/2-r; cap(x-dx,y-dy,x+dx,y+dy,r)
        else:
            for s in a:
                if s[0]=='c': circ(x+s[2],y+s[3],s[1])
                else: d.polygon([PX(x+u,y+v) for u,v in s[1]],fill=1)
    x=y=0.; ap=None; mode=1; reg=None; op=2; mxy=[1e9,1e9,-1e9,-1e9]
    for c in re.sub(r'%.*?%','',t,flags=re.S).replace('\n','').split('*'):
        if c.startswith('G04') or not c: continue
        if c=='G36': reg=[]; continue
        if c=='G37':
            if len(reg)>2: d.polygon([PX(*p) for p in reg],fill=1)
            reg=None; continue
        m=re.fullmatch(r'(?:G54)?D(\d\d+)',c)
        if m and int(m[1])>=10: ap=int(m[1]); continue
        g=re.match(r'G0?([123])(?!\d)',c)
        if g: mode=int(g[1])
        if c in('G75','G74','M02'): continue
        q=dict(re.findall(r'([XYIJ])([-+]?\d+)',c)); o=re.search(r'D0?([123])$',c)
        if o: op=int(o[1])
        nx,ny=(int(q['X'])/1e5 if 'X' in q else x),(int(q['Y'])/1e5 if 'Y' in q else y)
        if not q and not o: continue
        if op==3: flash(nx,ny)
        elif op==2:
            if reg is not None:
                if len(reg)>2: d.polygon([PX(*p) for p in reg],fill=1)
                reg=[(nx,ny)]
        else:
            pts=[(x,y)]
            if mode==1: pts.append((nx,ny))
            else:
                cx,cy=x+int(q.get('I',0))/1e5,y+int(q.get('J',0))/1e5; r=math.hypot(x-cx,y-cy); a0=math.atan2(y-cy,x-cx); a1=math.atan2(ny-cy,nx-cx)
                if mode==3 and a1<=a0+1e-9: a1+=2*math.pi
                if mode==2 and a1>=a0-1e-9: a1-=2*math.pi
                n=max(2,int(abs(a1-a0)/.15)+1); pts+=[(cx+r*math.cos(a0+(a1-a0)*i/n),cy+r*math.sin(a0+(a1-a0)*i/n)) for i in range(1,n)]+[(nx,ny)]
            if reg is not None: reg+=pts[1:]
            else:
                w=A[ap][1][0]/2
                for p,z in zip(pts,pts[1:]): cap(*p,*z,w)
            for u,v in pts: mxy=[min(mxy[0],u),min(mxy[1],v),max(mxy[2],u),max(mxy[3],v)]
        x,y=nx,ny
    return np.array(im),mxy
def drill(t):
    T={a:float(v) for a,v in re.findall(r'^(T\d+)C([\d.]+)',t,re.M)}; k=None; P=[]
    for l in t.splitlines():
        if re.fullmatch(r'T\d+',l): k=T[l]
        elif l.startswith('X'):
            v=[float(z) for z in re.findall(r'[XY](-?[\d.]+)',l)]; P.append((k,*v[:2],*(v[2:4] if 'G85' in l else v[:2])))
    return P
if __name__=='__main__':
    Z=zipfile.ZipFile(sys.argv[1]); G=lambda n:Z.read(n).decode(); NM={'L1':'Gerber_TopLayer.GTL','L2':'Gerber_InnerLayer1.G1','L3':'Gerber_InnerLayer2.G2','L4':'Gerber_BottomLayer.GBL','TM':'Gerber_TopSolderMaskLayer.GTS','BM':'Gerber_BottomSolderMaskLayer.GBS','TP':'Gerber_TopPasteMaskLayer.GTP','TS':'Gerber_TopSilkscreenLayer.GTO','BS':'Gerber_BottomSilkscreenLayer.GBO','OL':'Gerber_BoardOutlineLayer.GKO'}
    CU=[f'L{i+1}' for i in range(K_.NL)]; NM={**{k:'Gerber_TopLayer.GTL' if k=='L1' else 'Gerber_BottomLayer.GBL' if k==CU[-1] else f'Gerber_InnerLayer{k[1]}'.replace(k[1],str(int(k[1])-1))+f'.G{int(k[1])-1}' for k in CU},**{k:v for k,v in NM.items() if k[0]!='L'}}
    with ProcessPoolExecutor(8) as ex: R=dict(zip(NM,ex.map(render,[G(n) for n in NM.values()])))
    I={k:v[0] for k,v in R.items()}; o=R['OL'][1]; print('외곽 %.2f x %.2f mm'%(o[2]-o[0],o[3]-o[1]))
    via,pth,npth=[drill(G(f'Drill_{n}.DRL')) if f'Drill_{n}.DRL' in Z.namelist() else [] for n in('PTH_Through_Via','PTH_Through','NPTH_Through')]
    P=rt.load(); B=__import__('json').load(open(rt.B+'routes_board.json')); print('비아',len(via),'보드',len(B['vias']),dict(collections.Counter(v[0] for v in via)),'| 도금 구멍',dict(collections.Counter(v[0] for v in pth)),'| 비도금',[(v[0],round(v[1]-W2,2),round(v[2]+H2,2)) for v in npth])
    miss=[v for v in B['vias'] if not any(abs(v[1]+W2-h[1])<.02 and abs(v[2]-H2-h[2])<.02 and abs(v[3]-h[0])<.02 for h in via)]; print('거버에 없는 비아',len(miss))
    # 동박 연결
    lab=[]; n=0
    for l in CU: a,c=ni.label(I[l]); a[a>0]+=n; n+=c; lab.append(a)
    par=list(range(n+1))
    def fd(i):
        while par[i]!=i: par[i]=par[par[i]]; i=par[i]
        return i
    at=lambda a,x,y:a[int(round(-y*K+20)),int(round(x*K+20))]
    for d_,x0,y0,x1,y1 in via+pth:
        # 구멍 벽에 닿는 동박을 잇는다
        q=set()
        for a in lab:
            for t in range(16):
                r=d_/2+.03; q.add(int(at(a,(x0 if t<8 else x1)+r*math.cos(t*math.pi/8),(y0 if t<8 else y1)+r*math.sin(t*math.pi/8))))
        q=[z for z in q if z]
        for z in q[1:]: par[fd(z)]=fd(q[0])
    LI={l:i for i,l in enumerate(K_.CU)}; net=collections.defaultdict(set); own=collections.defaultdict(set); pin=0
    for p in P:
        if not p.net: 
            if p.ref=='MH': continue
        for l in ([1,2] if p.hole else p.L):
            dx=p.hw-.05 if p.hole else 0; c=at(lab[LI[l]],p.x+W2+dx,p.y-H2); pin+=1
            if not c: print('패드 자리에 동박 없음',p.name); continue
            net[p.net or 'NC '+p.name].add(fd(c)); own[fd(c)].add(p.net or 'NC '+p.name)
    print('패드',pin,'넷',len([k for k in net if k[:3]!='NC ']),'끊긴 넷',[k for k,v in net.items() if len(v)>1],'단락',[sorted(v) for v in own.values() if len(v)>1])
    # 구멍과 다른 넷 동박, 외곽과 동박
    yy,xx=np.mgrid[0:HH,0:W]; edge=np.minimum.reduce([xx-20,yy-20,W-21-xx,HH-21-yy])/K
    print('외곽에서 동박까지(mm)',{l:round(float(edge[I[l]].min()),2) for l in CU})
    for d_,x0,y0,*_ in npth: print('  비도금 구멍',d_,'에서 동박까지',{l:round(float(np.hypot(*(np.argwhere(I[l][int(-y0*K+20)-100:int(-y0*K+20)+100,int(x0*K+20)-100:int(x0*K+20)+100])-100).T).min()/K-d_/2),2) if I[l][int(-y0*K+20)-100:int(-y0*K+20)+100,int(x0*K+20)-100:int(x0*K+20)+100].any() else '>1' for l in CU})
    # 마스크와 페이스트
    pad=np.zeros((HH,W),bool); bad=[]
    for p in P:
        if 1 not in p.L: continue
        s=(slice(int(round((H2-p.y-p.hh)*K))+22,int(round((H2-p.y+p.hh)*K))+19),slice(int(round((p.x+W2-p.hw)*K))+22,int(round((p.x+W2+p.hw)*K))+19)); pad[s[0].start-3:s[0].stop+3,s[1].start-3:s[1].stop+3]=1
        cov=I['TM'][s].mean(); pc=I['TP'][s].mean(); cy,cx=int(round((H2-p.y)*K))+20,int(round((p.x+W2)*K))+20
        if not I['TM'][cy,cx]: bad.append(('마스크 안 열림',p.name))
        if not p.hole and p.ref!='MH' and pc<.5: bad.append(('페이스트 적음',p.name,round(float(pc),2)))
        if (p.hole or p.ref=='MH') and pc>0: bad.append(('관통 패드에 페이스트',p.name,round(float(pc),2)))
    print('패드 문제',bad[:20]); a,c=ni.label(I['TP']&~ni.binary_dilation(pad,iterations=4)); print('패드 밖 페이스트 조각',c)
    ex_=I['TM']&~ni.binary_dilation(pad,iterations=6); a,c=ni.label(ex_); print('패드 밖 마스크 열림',[(round(float((a==i).sum())/K/K,1),'mm2',[round((s[1].start-20)/K-W2,1),round(H2-(s[0].stop-20)/K,1),round((s[1].stop-20)/K-W2,1),round(H2-(s[0].start-20)/K,1)]) for i,s in enumerate(ni.find_objects(a),1) if (a==i).sum()>50])
    z=ex_&I['L1']; lz=np.unique(lab[0][z]); print('  그 안의 동박 넷',sorted({x for i in lz if i for x in own.get(fd(i),{'(넷 없음)'})}))
    s=I['TS']&I['TM']; a,c=ni.label(s); print('열린 마스크 위 실크',c,[(round(float(m[1])/K-.4-W2,1),round(H2+.4-float(m[0])/K,1),round(float(v)/K/K,3)) for m,v in zip(ni.center_of_mass(s,a,range(1,min(c,400)+1)),ni.sum(s,a,range(1,min(c,400)+1))) if v>K*K*.01][:20])
    print('뒷면 실크',int(I['BS'].sum()),'픽셀, 뒷면 마스크 열림',ni.label(I['BM'])[1],'곳')
    if len(sys.argv)>2:
        C=dict(zip(CU,[(200,60,50),(60,130,70),(190,130,40),(60,130,70),(60,130,70)][:K_.NL-1]+[(70,110,220)]))
        for l,c in C.items():
            im=np.zeros((HH,W,3),np.uint8)+12; im[I[l]]=c; f=Image.fromarray(im); d=ImageDraw.Draw(f); [d.ellipse((*PX(x-h/2,y+h/2),*PX(x+h/2,y-h/2)),fill=(235,235,235)) for h,x,y,*_ in via+pth+npth]; f.resize((W//2,HH//2)).save(f'{sys.argv[2]}/gbr_{l}.png')
        im=np.zeros((HH,W,3),np.uint8)+np.array((20,60,120),np.uint8); im[I['L1']]=(35,85,160); im[I['TM']]=(110,95,60); im[I['TM']&I['L1']]=(215,175,60); im[I['TP']]=(170,170,175); im[I['TS']&~I['TM']]=(245,245,245); im[I['TS']&I['TM']]=(255,0,255)
        f=Image.fromarray(im); d=ImageDraw.Draw(f); [d.ellipse((*PX(x-h/2,y+h/2),*PX(x+h/2,y-h/2)),fill=(0,0,0)) for h,x,y,*_ in pth+npth if h>.3]; f.resize((W//2,HH//2),Image.LANCZOS).save(f'{sys.argv[2]}/gbr_top.png')
