from sch import *
from doc6 import SIG,SPARE
pg=Page('MCU','59d6cd6bf37aaca8')
_g=json.load(open(B+'/mcu_geo.json')); _p=json.load(open(B+'/mcu_pos.json')); U={}
for k,v in _g.items():
    x,y=_p[k]; U[k]=pg.comp('MCU','U1',x,y,pins=[(a,b,px,py) for a,b,px,py,sd in v['pins']])
    if k=='1': continue
    for a,b,px,py,sd in v['pins']:
        if b in SPARE: pg.nc(U[k],a)
        else: pg.stub((x+px,y+py),SIG[b],'L' if sd=='left' else 'R',40)
# ---- U1.1 전원 유닛
u=U['1']; cx,cy=_p['1']; L,R=cx-110,cx+110
def bus(x0,x1,ys):
    ys=sorted(ys)
    for y in ys: pg.wire((x0,y),(x1,y))
    for a,b in zip(ys,ys[1:]): pg.wire((x1,a),(x1,b))
b=L-20; A,Bz,C=cy+180,cy+30,cy-120; XS=[b-250,b-200,b-150,b-100,b-50]
bus(L,b,[cy+80,cy+70,cy+60,cy+50]); pg.wire((b,cy+80),(b,A)); pg.dec('+3V3',XS[0],A,[C10U]+[C100N]*4); pg.wire((XS[-1],A),(b,A))
bus(L,b,[cy+40,cy+30,cy+20,cy+10,cy]); pg.dec('+3V3',XS[0],Bz,[C10U]+[C100N]*4); pg.wire((XS[-1],Bz),(b,Bz))
bus(L,b,[cy-30,cy-40]); pg.wire((b,cy-40),(b,C))
pg.rail(C,XS[2:]+[b])
for x,c in zip(XS[2:],(C4U7,C100N,C100N)): pg.vcap(c,'C',x,C)
fb=pg.comp('C1002','L',XS[0]+50,C); pg.wire(fb('2'),(XS[2],C)); pg.wire(fb('1'),(XS[0],C)); pg.wire((XS[0],C),(XS[0],C+20)); pg.pwr('+3V3',XS[0],C+20)
pg.wire((XS[2],C),(XS[2],C+20)); pg.pwr('+3V3A',XS[2],C+20)
r=R+20
bus(R,r,[cy+80,cy+70]); l=pg.comp('C167874','L',r+40,A); pg.wire((r,cy+80),(r,A)); pg.wire((r,A),l('1'))
bus(R,r,[cy+50-10*i for i in range(5)]); n=(r+80,A); pg.wire(l('2'),n); pg.wire((r,cy+50),(r+80,cy+50)); pg.wire((r+80,cy+50),n)
X=[r+120+50*i for i in range(7)]; pg.wire(n,(X[0],A)); pg.rail(A,X)
for x,c in zip(X,[C22U]*2+[C100N]*5): pg.vcap(c,'C',x,A)
pg.wire((X[-1],A),(X[-1],A+20)); pg.pwr('VDD_SOC',X[-1],A+20)
for k,big,x,y in(('VDD_PMCCAP',C4U7,X[2],Bz),('VDD_OTPCAP',C4U7,X[5],Bz),('VDD_PHY0CAP',C10U,X[2],C),('VDD_PHY1CAP',C10U,X[5],C)):
    pg.stub(u(k),k,'R'); pg.dec(k,x,y,[big,C100N])
g=[v[:2] for v in u.pins.values() if v[1]==cy-140]; yb=cy-150
for x,y in g: pg.wire((x,y),(x,yb))
pg.rail(yb,[x for x,_ in g]+[cx]); pg.wire((cx,yb),(cx,C-50)); pg.gnd(cx,C-50)
# ---- 크리스털 (CL 10 pF + 12 pF×2, WISH40-HE 와 같음)
x,y=210,750
q=pg.comp('C70583','X',x,y,90); t,bt=y+50,y-50
c1=pg.comp(C12P,'C',x-60,t); c2=pg.comp(C12P,'C',x-60,bt); gx=x-100
pg.wire(q('OSC2'),(x-10,t)); pg.wire(c1('2'),(x-10,t)); pg.wire((x-10,t),(x+90,t)); pg.port('XTALO',x+90,t,'R')
pg.wire(q('OSC1'),(x+10,bt)); pg.wire(c2('2'),(x+10,bt)); pg.wire((x+10,bt),(x+90,bt)); pg.port('XTALI',x+90,bt,'R')
pg.wire(q('2'),(x+10,t+20),(gx,t+20),(gx,t)); pg.wire(c1('1'),(gx,t)); pg.wire((gx,t),(gx,bt)); pg.wire(c2('1'),(gx,bt))
pg.wire(q('4'),(x-10,bt-20),(gx,bt-20)); pg.wire((gx,bt),(gx,bt-20)); pg.wire((gx,bt-20),(gx,bt-40)); pg.gnd(gx,bt-40)
# ---- 리셋 / 부트 / 웨이크업 : 노드 x=240, 포트 x=300
nx,px=240,300
y=570; sw=pg.comp('C139797','SW',nx-80,y-5); r=pg.comp(R10K,'R',nx,y+30,270); pg.pwr('+3V3',nx,y+60); pg.wire((nx,y+60),r('1')); pg.wire(r('2'),(nx,y))
pg.wire(sw('2'),(nx,y)); pg.vcap(C100N,'C',nx,y,drop=30); pg.wire(sw('3'),(sw('3')[0],y-70)); pg.gnd(sw('3')[0],y-70); pg.nc(sw,1,4)
pg.wire((nx,y),(px,y)); pg.port('RSTN',px,y,'R')
y=390; sw=pg.comp('C139797','SW',nx-80,y+15); pg.wire(sw('2'),(nx,y+20),(nx,y+50)); pg.pwr('+3V3',nx,y+50); pg.nc(sw,1,3)
pg.wire(sw('4'),(nx,y)); pg.pd(R10K,nx,y,'BOOT_MODE0','R',px-nx)
pg.pd(R10K,nx,260,'BOOT_MODE1','R',px-nx)
pg.pu(R10K,nx,30,'WKUP','R',px-nx)
# ---- 유저 버튼 (번호는 다른 페이지가 밀리지 않게 직접 지정)
nx,px,y=600,660,100; sw=pg.comp('C139797','SW9',nx-80,y-5); r=pg.comp(R10K,'R46',nx,y+30,270); pg.pwr('+3V3',nx,y+60); pg.wire((nx,y+60),r('1')); pg.wire(r('2'),(nx,y))
pg.wire(sw('2'),(nx,y)); pg.wire(sw('3'),(sw('3')[0],y-50)); pg.gnd(sw('3')[0],y-50); pg.nc(sw,1,4); pg.wire((nx,y),(px,y)); pg.port('BTN_USER',px,y,'R')
