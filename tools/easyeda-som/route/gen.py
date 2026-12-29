"""SoM 배선 모델: 35x30 mm, 단면 실장, 6층. 좌표는 기존 보드(tools/easyeda)의 가로 화면 mm 를 그대로 쓰고 외곽만 잘라낸다.
아래 setdefault 가 확정값이다. JX 커넥터 중심(MCU 오른쪽 끝에 맞춤), SHV 이더넷 세로 구간과 커넥터 핀의 차이, NW 신호 폭.
기존 보드의 부품 자료(tools/easyeda/build/)를 읽는다. 없으면 tools/easyeda/README.md 순서로 먼저 만든다."""
import os
for k_,v_ in dict(VAR='V',NW='.1',JX='44.201',PCL='1',SHV='1.2').items(): os.environ.setdefault(k_,v_)
import sys,json,math,os
T_=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); R=T_+'/easyeda'; sys.path[:0]=[R,R+'/pcb',R+'/route']
import place as pl; from doc6 import SIG
import numpy as np; from scipy.optimize import linear_sum_assignment as LSA
D=os.path.dirname(os.path.abspath(__file__))+'/'
MID=os.environ.get('VAR')=='V'; YS=-.71 if MID else .35; UY=-1.06 if MID else 0; CEN=os.environ.get('VAR')=='C'; XS=3.47 if CEN else 0; X0,Y0,X1,Y1=26.3+XS,20.0+YS,61.3+XS,50.0+YS; JX=43.401 if CEN else float(os.environ.get('JX','42.601')); PC=(JX-7.6,JX-6.4) if CEN or os.environ.get('PCL') else (JX-7.2,JX-6.0); CY=2.05+float(os.environ.get('SH','.85'))
CORE='U1 C1 C2 C3 C4 C5 C6 C7 C8 C9 C10 C11 C12 C13 C14 C15 C16 C17 C18 C19 C20 C21 C22 C23 C24 C25 C26 C27 C28 L1 L2 X1 C29 C30 R15 R21'.split()
STR='R1 R2 R3 R4 C31 R13 R14 R19 R20 R22 R23 R37 R38 C59 R39 C60'.split()
HOLES=[(x,y) for x in(X0+2.4,X1-2.4) for y in(Y0+2.4,Y1-2.4)]
def raw(r): return [(q[0],39-q[2],34.29-q[1],q[4],q[3],q[5],q[6]) for q in pl.geom(r)[1]]
def ctr(r):
    b=pl.geom(r)[0]; return 39-(b[1]+b[3])/2,34.29-(b[0]+b[2])/2
LX,LY=[float(v) for v in os.environ.get('L2','40.95,42.49').split(',')]
PADS=[]   # (이름, x,y,w,h, 넷, 모양)
def put(r,cx=None,cy=None,turn=0):
    ox,oy=ctr(r)
    for n,x,y,w,h,net,sh in raw(r):
        dx,dy=x-ox,y-oy
        for _ in range(turn): dx,dy,w,h=-dy,dx,h,w
        PADS.append((r+'.'+n,(ox if cx is None else cx)+dx,(oy if cy is None else cy)+dy,w,h,net,sh))
for r in CORE:
    if MID and r=='L2':   # FNR3015 3x3 (EasyEDA 풋프린트: 패드 2.72x1.30, 중심 ±1.35)
        q=raw('L2'); PADS+=[('L2.'+n,LX+(-1.35 if y<43.4 else 1.35),LY,1.30,2.72,net,sh) for n,x,y,w,h,net,sh in q]; continue
    put(r,*((37.72,ctr(r)[1]) if CEN and r=='C7' else (None,ctr(r)[1]-.15) if MID and r in('C6','C7') else (None,None)))
UX=62.2 if CEN else 29.6; put('U11',UX-.021,31.0+UY,1); put('U10',UX+.009,40.65+UY,1)
BALL={p[0][3:]:p for p in PADS if p[0].startswith('U1.')}; at={}
for p in BALL.values(): at.setdefault(p[5],(p[1],p[2]))
# ---- 풀업·스트랩·디커플링 16개: 한 열, 같은 간격·방향 (전원/GND 쪽이 왼쪽, 신호가 MCU 쪽)
COL=['R2','R3','R39','R22','R23','R14','R13','C60','R20','R19','R4','R1','C31','C59','R37','R38']; CX=33.55
POS={r:(CX,round((Y0+Y1)/2+(i-7.5)*1.25,3)) for i,r in enumerate(COL)}
if CEN: POS['C60']=(UX-1.1,36.4); POS['C59']=(UX+1.1,36.4)
for r_,(x,y) in POS.items():
    q=raw(r_); hor=abs(q[0][1]-q[1][1])>.5; k0=len(PADS); put(r_,x,y,0 if hor else 1)
    a,b=PADS[k0:k0+2]; sg=(lambda n:n not in('GND','+3V3')) if r_ not in('C59','C60') else (lambda n:n=='GND')
    left=a if a[1]<b[1] else b
    if sg(left[5]): del PADS[k0:]; put(r_,x,y,2 if hor else 3)
# ---- 커넥터: EasyEDA 풋프린트(패드 길이 1.0, 줄 중심 ±1.35, 피치 0.4)
J={'J1':(JX,Y0+CY,1),'J2':(JX,Y1-CY,-1)}      # 중심 x,y, 안쪽(MCU 쪽) 방향
PIN={}
for j,(cx,cy,s) in J.items():
    for k in range(40):
        for row,sg in(('i',s),('o',-s)): PIN[f'{j}.{row}{k}']=(round(cx-7.8+.4*k,3),cy+sg*1.35)
    for sx in(-1,1):
        for sg in(-1,1): PADS.append((f'{j}.M{sx}{sg}',cx+sx*(7.8+.475),cy+sg*1.35,.35,1.0,'GND','RECT'))
PW=float(os.environ.get('PW','.25'))   # DF40 핀 패드 폭(라이브러리 0.20, JLC 최소 0.25), 길이 1.0
TPT={'TP.1','TP.2'}   # 도금 구멍 0.6(집게 핀 끝이 앉는 자리). 나머지는 윗면에 U10·U11 패드가 있어 뚫지 못한다
# ---- 아랫면 JTAG 패드 2x5, 1.27 mm (BARAM-JTAG 10핀과 같은 순서). 아래에서 볼 때 1번이 왼쪽 위
TPX,TPY=27.935,(Y0+Y1)/2-.4; TPN=['+3V3','JTAG_TDO','JTAG_TDI','JTAG_TCK','JTAG_TMS','JTAG_TRST','DBG_RX','DBG_TX','GND','GND']
if os.environ.get('TP','1')=='1': PADS+=[(f'TP.{i+1}',TPX+(.635 if i%2==0 else -.635),TPY+(i//2-2)*1.27,*((1.0,1.0) if f'TP.{i+1}' in TPT else (.8,.8)),n,'ELLIPSE') for i,n in enumerate(TPN)]
AS={}
def pin(j,x): return f'{j}.i{round((x-(J[j][0]-7.8))/.4)}'
a_,b_=PC
for j,L in (('J1',((a_-.2,'PHY0_RD_N'),(a_+.2,'PHY0_RD_P'),(b_-.2,'PHY0_TD_N'),(b_+.2,'PHY0_TD_P'))),('J2',((a_-.2,'PHY1_TD_P'),(a_+.2,'PHY1_TD_N'),(b_-.2,'PHY1_RD_P'),(b_+.2,'PHY1_RD_N'),(JX+7.0,'USB0_DN'),(JX+7.4,'USB0_DP'),(JX+6.6,'GND'),(JX+7.8,'GND')))):
    for x,n in L+((a_-.6,'GND'),(a_+.6,'GND'),(b_+.6,'GND')):
        if x>JX-7.9: AS[pin(j,x)]=n
inner=('FLASH_','EE_','XTAL'); OUT=[n for n in SIG.values() if not n.startswith(inner) and 'RBIAS' not in n and n not in AS.values()]
PWR={'J1':['o38','o39','i39'],'J2':['o36','o37','o38']}
for j in J:
    for k in PWR[j]: AS[f'{j}.{k}']='+3V3'
gnd={'J1':['o2','o6','o11','o16','o21','o26','o31','o35','i12','i20','i28','i35'],'J2':['o2','o6','o11','o16','o21','o26','o31','o39','i13','i24']}
for j in J:
    for k in gnd[j]: AS[f'{j}.{k}']='GND'
fr=[p for p in PIN if p not in AS]; print('신호',len(OUT)+10,'빈 핀',len(fr),'GND',sum(v=='GND' for v in AS.values()),'3V3',sum(v=='+3V3' for v in AS.values()))
def assign(seed=0,wy=.35):
    g=np.random.default_rng(seed); cx,cy=47.0,34.29; c=np.zeros((len(OUT),len(fr)))
    for i,n in enumerate(OUT):
        x,y=at[n]
        for k,p in enumerate(fr):
            px,py=PIN[p]; d=abs(px-(cx+(x-cx)*1.35-3.8*0))+abs(py-y)*wy+(0 if p[3]=='i' else .3)
            c[i,k]=d**1.5+g.random()*.6*(seed>0)
    a,b=LSA(c); return {fr[j]:OUT[i] for i,j in zip(a,b)}
def build(seed=0,over=None):
    A=dict(AS); A.update(over or assign(seed)); A={k:v for k,v in A.items()}; P=list(PADS)
    for p,(x,y) in PIN.items(): P.append((p,x,y,PW,1.0,A.get(p,''),'RECT'))
    return P,A
# ---- 손 배선: 지금 보드의 DCDC·크리스털·VDD_SOC·GND 볼 묶음은 그대로, 이더넷·USB 페어는 커넥터까지 새로
import io,contextlib
_cwd=os.getcwd(); os.chdir(R+'/route')
import manual as MN; os.chdir(_cwd)
keep={'VDD_SOC','XTALI','XTALO','+3V3A',MN.NET('L2.1')}
inb=lambda p:X0<p[0]<X1 and Y0<p[1]<Y1
T=[t for t in MN.T if all(map(inb,t[3])) and (t[0] in keep or t[0]=='GND' and all(43<p[0]<50 and 31<p[1]<37 for p in t[3]))]
V=[v for v in MN.V if inb(v[1:]) and (v[0] in keep or v[0]=='GND' and 43<v[1]<50 and 31<v[2]<37)]
fy=lambda p:(p[0],45.65) if abs(p[1]-45.7)<1e-6 else p
T=[(n,l,w,[fy(p) for p in q]) if n=='VDD_SOC' else (n,l,w,q) for n,l,w,q in T]; V=[(n,)+fy((x,y)) if n=='VDD_SOC' else (n,x,y) for n,x,y in V]
if MID:
    sw=MN.NET('L2.1'); T=[t for t in T if not(t[0]==sw) and not(t[0]=='VDD_SOC' and all(p[0]<45 and p[1]>41 for p in t[3]))]; V=[v for v in V if not(v[0]=='VDD_SOC' and v[1]<45 and v[2]>42)]
    T+=[(sw,1,.35,[(42.6,38.69),(43.4,39.49)]),(sw,1,.5,[(43.4,39.49),(43.4,39.95),(43.1,40.25)]),(sw,1,.8,[(43.1,40.25),(LX-.7,40.25),(LX-1.35,40.9),(LX-1.35,41.4)]),
        ('VDD_SOC',1,1.2,[(LX+1.35,LY+.3),(44.1,LY+.3)]),('VDD_SOC',1,.5,[(42.2,43.3),(42.2,43.8),(42.4,44.0),(45.55,44.0)]),('VDD_SOC',1,.5,[(44.4,44.0),(44.4,42.9)])]
    V+=[('VDD_SOC',x,44.0) for x in(43.45,44.15,44.85,45.55)]   # 패드(L2, C14)에 걸치지 않게 그 아래 한 줄로
    T=[t for t in T if not(t[0]=='VDD_SOC' and all(51<p[0]<52.2 and p[1]>42 for p in t[3]))]; V=[(n,x,41.47 if n=='VDD_SOC' and 51<x<52.2 and y==43.7 else y) for n,x,y in V]; T+=[('VDD_SOC',1,.5,[(51.6,42.49),(51.6,41.47)]),('VDD_SOC',1,.5,[(51.25,41.47),(51.95,41.47)])]   # C15 비아는 패드 위쪽

HY=min(44.4,Y1-CY-1.35-1.1)
SHV=float(os.environ.get('SHV','0')); av,bv=a_-SHV,b_-SHV
def jog(v,p,iy,s): return [(v,iy)] if not SHV else [(v,iy+s*(1.6+SHV)),(p,iy+s*1.6),(p,iy)]
EW,UW2,PH=.12,.14,.15           # 이더넷 폭, USB 폭, 페어 중심 간격의 절반 (route/zdiff.py: 99.7/91.6 옴)
def tail(P,px,py,s):            # 커넥터 패드 중심으로 벌려 붙인다 (s: 패드 쪽 y 방향)
    return P[:-1]+[(P[-1][0],py-s*.82),(px,py-s*.62),(px,py)]
IY1,IY2=Y0+CY+1.35,Y1-CY-1.35
def turn(P,px,c):   # USB: 가로로 온 페어(간격 0.30)를 45도 한 번으로 핀 중심선(간격 0.40)에 내린다. c 는 모따기 길이
    y=P[3][1]; return P[:3]+[(px+c,y),(px,y+c),(px,IY2)]
def fit(q):
    """45도가 아닌 짧은 사선을 없앤다: 나란한 두 선 사이의 사선은, 그 옆 45도 선을 늘이거나 줄여 핀(볼) 중심선에 바로 맞춘다"""
    q=[p for i,p in enumerate(q) if i==0 or math.dist(p,q[i-1])>1e-6]; d=lambda i:(q[i+1][0]-q[i][0],q[i+1][1]-q[i][1]); ax=lambda v:min(map(abs,v))<2e-3; dg=lambda v:abs(abs(v[0])-abs(v[1]))<2e-3
    def x(i,j):   # 토막 i 와 j 를 늘인 선의 교점
        (a,b),(u,v),(c,e),(s,t)=q[i],d(i),q[j],d(j); k=((c-a)*t-(e-b)*s)/(u*t-v*s); return (a+k*u,b+k*v)
    i=0
    while i<len(q)-1:
        if ax(d(i)) or dg(d(i)): i+=1; continue
        if i+2<len(q)-1 and dg(d(i+2)) and ax(d(i-1)): q[i:i+3]=[x(i-1,i+2)]
        elif i>1 and dg(d(i-2)) and ax(d(i+1)): q[i-1:i+2]=[x(i-2,i+1)]
        else: raise SystemExit(('사선을 맞추지 못함',q[i],q[i+1]))
        i=0
    return q
for net,row,C,xp,xn,py,s in(
  ('PHY0_TD',34.69,[(41.2,34.49),(41.1,34.49),(40.5,33.89),(bv+.5,33.89),(bv,33.391)]+jog(bv,b_,IY1,1),b_+.2,b_-.2,IY1,-1),
  ('PHY0_RD',35.49,[(41.2,35.29),(40.5,35.29),(40.3,35.09),(av+.5,35.09),(av,34.591)]+jog(av,a_,IY1,1),a_+.2,a_-.2,IY1,-1),
  ('PHY1_TD',36.29,[(41.2,36.09),(40.5,36.09),(40.3,36.29),(av+.5,36.29),(av,36.789)]+jog(av,a_,IY2,-1),a_-.2,a_+.2,IY2,1),
  ('PHY1_RD',37.09,[(41.2,36.89),(41.1,36.89),(40.5,37.49),(bv+.5,37.49),(bv,37.989)]+jog(bv,b_,IY2,-1),b_-.2,b_+.2,IY2,1)):
    a,b=MN.offset(C,PH),MN.offset(C,-PH); p,n=(a,b) if a[0][1]<b[0][1] else (b,a)
    T+=[(net+'_P',1,EW,[(42.6,row),(42.2,row-.4),(41.45,row-.4)]+tail(p,xp,py,s)),(net+'_N',1,EW,[(41.8,row),(41.4,row)]+tail(n,xn,py,s))]
T=[(n,l,w,fit(q)) if n[:3]=='PHY' and n[-2:] in('_P','_N') else (n,l,w,q) for n,l,w,q in T]
C=[(55.85,37.9),(55.85,HY-.5),(55.35,HY),(JX+7.4,HY),(JX+7.2,HY+.1),(JX+7.2,IY2)] if MID else [(55.85,37.9),(55.85,44.7),(55.35,45.2),(JX+7.7,45.2),(JX+7.2,45.7),(JX+7.2,IY2)]; a,b=MN.offset(C,PH),MN.offset(C,-PH); DN,DP=(a,b) if a[0][0]<b[0][0] else (b,a)
T+=[('USB0_DN',1,.127,[(51.4,37.09),(51.8,37.49),(53.0,37.49)]),('USB0_DN',1,UW2,[(53.0,37.49),(DN[0][0]-.3,37.49),(DN[0][0],37.79)]+turn(DN,JX+7.0,.45)),
    ('USB0_DP',1,UW2,[(52.2,37.09),(DP[0][0]-.4,37.09),(DP[0][0],37.49)]+turn(DP,JX+7.4,.2))]
# 플래시 IO0: 핀이 JTAG 구멍에 둘러싸여, 핀 위와 구멍 사이 0.5 틈으로 윗면에서 빼고 비아는 그 밖에 둔다
T+=[('FLASH_IO0',1,.1,[(27.545,33.471),(27.545,32.317),(27.762,32.1),(29.3,32.1),(29.6,31.8),(29.6,31.39)]),('FLASH_IO0',11,.1,[(29.6,31.39),(29.701,31.39)])]; V+=[('FLASH_IO0',29.6,31.39)]
SOC=[z for l,n,z in __import__('zones').ZONES if n=='VDD_SOC'][0]
BRD=[(X0+.3,Y0+.3),(X1-.3,Y0+.3),(X1-.3,Y1-.3),(X0+.3,Y1-.3)]
ZN=[('GND',[BRD]),('+3V3',[BRD,SOC]),('VDD_SOC',[SOC])]
KEEP=[('VDD_SOC',47.3,36.3,48.3,39.0),('VDD_SOC',47.5,34.7,48.2,35.5),('VDD_SOC',45.2,33.05,53.7,33.95),('VDD_SOC',51.3,27.1,53.4,28.95)]
