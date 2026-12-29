from sch import *
from nets_som import SIG,SPARE
pg=Page('MCU',IDS['pages']['MCU'])
_g=json.load(open(B+'/mcu_geo.json')); _p=json.load(open(B+'/mcu_pos.json')); U={}
for k,v in _g.items():
    x,y=_p[k]; U[k]=pg.comp('MCU','U1',x,y,pins=[(a,b,px,py) for a,b,px,py,sd in v['pins']])
    if k=='1': continue
    for a,b,px,py,sd in v['pins']:
        if b in SPARE: pg.nc(U[k],a)
        else: pg.stub((x+px,y+py),SIG[b],'L' if sd=='left' else 'R',40)
# 부품 번호는 기존 보드와 같다(같은 번호 = 같은 역할, 같은 값)
C=lambda a,*v:[(p,f'C{a+i}') for i,p in enumerate(v)]
# ---- U1.1 전원 유닛
u=U['1']; cx,cy=_p['1']; L,R=cx-110,cx+110
def bus(x0,x1,ys):
    ys=sorted(ys)
    for y in ys: pg.wire((x0,y),(x1,y))
    for a,b in zip(ys,ys[1:]): pg.wire((x1,a),(x1,b))
D=50   # 레일에서 GND 까지
b=L-20; A,Bz,E=cy+180,cy+30,cy-120; XS=[b-250,b-200,b-150,b-100,b-50]
bus(L,b,[cy+80,cy+70,cy+60,cy+50]); pg.wire((b,cy+80),(b,A)); pg.dec('+3V3',XS[0],A,C(1,C10U,*[C100N]*4),gy=A-D); pg.wire((XS[-1],A),(b,A))
bus(L,b,[cy+40,cy+30,cy+20,cy+10,cy]); pg.dec('+3V3',XS[0],Bz,C(6,C10U,*[C100N]*4),gy=Bz-D); pg.wire((XS[-1],Bz),(b,Bz))
bus(L,b,[cy-30,cy-40]); pg.wire((b,cy-40),(b,E))
pg.dec(None,XS[2],E,C(11,C4U7,C100N,C100N),gy=E-D); pg.wire((XS[-1],E),(b,E))
fb=pg.comp('C1002','L1',XS[0]+50,E); pg.wire(fb('2'),(XS[2],E)); pg.wire(fb('1'),(XS[0],E)); pg.wire((XS[0],E),(XS[0],E+20)); pg.pwr('+3V3',XS[0],E+20)
pg.wire((XS[2],E),(XS[2],E+20)); pg.pwr('+3V3A',XS[2],E+20)
r=R+20
bus(R,r,[cy+80,cy+70]); l=pg.comp('C167753','L2',r+40,A); pg.wire((r,cy+80),(r,A)); pg.wire((r,A),l('1'))   # 3.0x3.0x1.5: 커넥터 간격 3.0 아래
bus(R,r,[cy+50-10*i for i in range(5)]); n=(r+80,A); pg.wire(l('2'),n); pg.wire((r,cy+50),(r+80,cy+50)); pg.wire((r+80,cy+50),n)
X=[r+120+50*i for i in range(7)]; pg.wire(n,(X[0],A)); pg.dec(None,X[0],A,C(14,C22U,C22U,*[C100N]*5),gy=A-D)
pg.wire((X[-1],A),(X[-1],A+20)); pg.pwr('VDD_SOC',X[-1],A+20)
for k,a,big,x,y in(('VDD_PMCCAP',21,C4U7,X[2],Bz),('VDD_OTPCAP',23,C4U7,X[5],Bz),('VDD_PHY0CAP',25,C10U,X[2],E),('VDD_PHY1CAP',27,C10U,X[5],E)):
    pg.stub(u(k),k,'R'); pg.dec(k,x,y,C(a,big,C100N),gy=y-D)
g=[v[:2] for v in u.pins.values() if v[1]==cy-140]; yb=cy-150
for x,y in g: pg.wire((x,y),(x,yb))
pg.rail(yb,[x for x,_ in g]+[cx]); pg.wire((cx,yb),(cx,E-D)); pg.gnd(cx,E-D)
# ---- 크리스털 (CL 10 pF + 12 pF×2)
x,y=210,750
q=pg.comp('C70583','X1',x,y,90); t,bt=y+50,y-50
c1=pg.comp(C12P,'C29',x-60,t); c2=pg.comp(C12P,'C30',x-60,bt); gx=x-100
pg.wire(q('OSC2'),(x-10,t)); pg.wire(c1('2'),(x-10,t)); pg.wire((x-10,t),(x+90,t)); pg.port('XTALO',x+90,t,'R')
pg.wire(q('OSC1'),(x+10,bt)); pg.wire(c2('2'),(x+10,bt)); pg.wire((x+10,bt),(x+90,bt)); pg.port('XTALI',x+90,bt,'R')
pg.wire(q('2'),(x+10,t+20),(gx,t+20),(gx,t)); pg.wire(c1('1'),(gx,t)); pg.wire((gx,t),(gx,bt)); pg.wire(c2('1'),(gx,bt))
pg.wire(q('4'),(x-10,bt-20),(gx,bt-20)); pg.wire((gx,bt),(gx,bt-20)); pg.wire((gx,bt-20),(gx,bt-40)); pg.gnd(gx,bt-40)
# ---- 리셋 / 웨이크업 / 부트 기본값. 버튼은 캐리어에 둔다
x0,x1=110,270
pg.up(R10K,'R1',x0,460,'RSTN','+3V3',l=40); pg.cg(C100N,'C31',x0,460,390)
pg.up(R10K,'R4',x1,460,'WKUP','+3V3',l=40)
pg.node(R10K,'R2',x0,310,'BOOT_MODE0',gy=240,l=40); pg.node(R10K,'R3',x1,310,'BOOT_MODE1',gy=240,l=40)
