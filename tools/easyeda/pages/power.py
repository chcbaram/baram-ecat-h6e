from sch import *
pg=Page('POWER','46bb62aec76821a8')
def psw(x,y,vin):
    """USB VBUS -> PTC -> LM66100(역전류 차단) -> +5V. y = VIN 선, GND 는 y-70"""
    pg.pwr(vin,x,y+20); pg.wire((x,y+20),(x,y))
    f=pg.comp('C210834','F',x+60,y); pg.wire((x,y),f('1'))
    a=(x+120,y); pg.wire(f('2'),a); pg.vcap(C1U,'C',x+120,y,drop=30)
    u=pg.comp('C2869734','U',x+250,y-10); pg.wire(a,u('VIN'))
    o=(x+330,y); pg.wire(u('VOUT'),o)
    pg.wire(u('CE#'),(x+190,y-20),(x+190,y-50),(x+330,y-50),o)
    pg.wire(u('GND'),(x+170,y-10),(x+170,y-70)); pg.gnd(x+170,y-70)
    pg.nc(u,'ST','NC')
    b=(x+390,y); pg.wire(o,b); pg.vcap(C10U,'C',b[0],y,drop=30); pg.wire(b,(b[0],y+20)); pg.pwr('+5V',b[0],y+20)
psw(190,900,'USB0_VBUS')
psw(1070,900,'DBG_VBUS')
# ---- 3.3 V 벅. GND 는 모두 y-120
x,y=160,500; g=y-120
pg.pwr('+5V',x,y+20); pg.wire((x,y+20),(x,y))
c2=(x+50,y); pg.wire((x,y),c2); pg.vcap(C22U,'C',x,y,drop=80); pg.vcap(C100N,'C',x+50,y,drop=80)
u=pg.comp('C141836','U',x+190,y-10,180)
e1=(x+110,y); pg.wire(c2,e1); pg.wire(e1,u('VIN'))
pg.wire(u('EN'),(x+240,y-20),(x+240,y-40),(x+110,y-40),e1)
pg.wire(u('GND'),(x+260,y-10),(x+260,g)); pg.gnd(x+260,g)
l=pg.comp('C167869','L',x+300,y); pg.wire(u('SW'),l('1'))
o=(x+350,y); pg.wire(l('2'),o)
r1=pg.comp(R100K,'R',x+350,y-20,270); r2=pg.comp(R22K,'R',x+350,y-80,270)
m=(x+350,y-50); pg.wire(r1('2'),m); pg.wire(m,r2('1')); pg.wire(r2('2'),(x+350,g)); pg.gnd(x+350,g)
pg.wire(u('FB'),(x+130,y-20),(x+130,y-60),(x+310,y-60),(x+310,y-50),m)
o2=(x+400,y);o3=(x+450,y); pg.wire(o,o2);pg.wire(o2,o3); pg.vcap(C22U,'C',x+400,y,drop=80); pg.vcap(C100N,'C',x+450,y,drop=80)
pg.wire(o3,(x+450,y+20)); pg.pwr('+3V3',x+450,y+20)
# ---- 5 V 감시
x=1140
pg.pwr('+5V',x,y+20)
r3=pg.comp(R100K,'R',x,y-20,270); r4=pg.comp(R100K,'R',x,y-90,270)
pg.wire((x,y+20),r3('1')); m=(x,y-50); pg.wire(r3('2'),m); pg.wire(m,r4('1')); pg.wire(r4('2'),(x,g)); pg.gnd(x,g)
n=(x+50,y-50); pg.wire(m,n); c=pg.comp(C100N,'C',x+50,y-90,270); pg.wire(n,c('1')); pg.wire(c('2'),(x+50,g)); pg.gnd(x+50,g)
pg.wire(n,(x+90,y-50)); pg.port('V5_SENSE',x+90,y-50,'R')
# ---- 전원 LED
x=1400
pg.pwr('+3V3',x,y+20); d=pg.comp('C2297','LED',x,y-20,90); pg.wire((x,y+20),d('A'))
r=pg.comp(R1K,'R',x,y-90,270); pg.wire(d('K'),r('1')); pg.wire(r('2'),(x,g)); pg.gnd(x,g)
