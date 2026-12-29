from sch import *
pg=Page('POWER',IDS['pages']['POWER'])
# ---- USB (기존 보드와 같은 회로)
cx,cy=200,905; j=pg.comp('C165948','USB1',cx,cy,0,True); X=cx+35; g=cy-130; Y=lambda d:cy+d
pg.text(cx-55,cy+110,'USB0',20)
pg.wire(j('A1B12'),(X+10,Y(55)),(X+10,Y(-55))); pg.wire(j('B1A12'),(X+10,Y(-55))); pg.wire((X+10,Y(-55)),(X+10,g)); pg.gnd(X+10,g)
pg.wire(j('A4B9'),(X+20,Y(45))); pg.wire(j('B4A9'),(X+20,Y(-45)),(X+20,Y(45))); pg.wire((X+20,Y(45)),(X+160,Y(45))); pg.wire((X+160,Y(45)),(X+160,Y(65))); pg.pwr('USB0_VBUS',X+160,Y(65))
pg.wire(j('A7'),(X+30,Y(-5)),(X+30,Y(15))); pg.wire(j('B7'),(X+30,Y(15)))
pg.wire(j('B6'),(X+40,Y(-15)),(X+40,Y(5))); pg.wire(j('A6'),(X+40,Y(5)))
d=pg.comp('C2827654','D1',X+210,Y(5),180)
pg.wire((X+30,Y(15)),d('4')); pg.wire((X+40,Y(5)),(X+130,Y(5)),(X+130,Y(-5)),d('6')); pg.wire(d('5'),(X+160,Y(5)),(X+160,Y(45)))
pg.stub(d('3'),'USB0_DN','R',50); pg.stub(d('1'),'USB0_DP','R',50); pg.wire(d('2'),(X+270,Y(5)),(X+270,g)); pg.gnd(X+270,g)
for pin,x,r in(('A5',X+100,'R24'),('B5',X+60,'R25')):
    pg.wire(j(pin),(x,j(pin)[1])); pg.wire((x,j(pin)[1]),(x,cy-65)); pg.cg(R5K1,r,x,cy-65,g)
b=cx-55; ys=[-25,-35,-45,-55]
for n,y in zip('4321',ys): pg.wire(j(n),(b,Y(y)))
for a,c in zip(ys,ys[1:]): pg.wire((b,Y(a)),(b,Y(c)))
pg.wire((b,Y(-55)),(b,g)); pg.gnd(b,g); pg.nc(j,'A8','B8')
# ---- 5 V 입력(PTC)과 3.3 V 벅. GND 는 모두 USB 와 같은 높이
x,y=790,895; pg.text(x-20,cy+110,'5V / 3.3V',20)
pg.pwr('USB0_VBUS',x,y+20); pg.wire((x,y+20),(x,y)); f=pg.H('C210834','F1',x+20,y); pg.wire((x,y),f('1')); s=x+110
pg.wire(f.o,(s,y)); pg.wire((s,y),(s,y+20)); pg.pwr('+5V',s,y+20); pg.cg(C22U,'C36',s,y,g)
u=s+150; ic=pg.comp('C141836','U4',u,y-10,180); e=(u-80,y); pg.wire((s,y),e); pg.wire(e,ic('VIN'))
pg.wire(ic('EN'),(u+50,y-20),(u+50,y-40),(u-80,y-40),e); pg.wire(ic('GND'),(u+70,y-10),(u+70,g)); pg.gnd(u+70,g)
l=pg.H('C167869','L3',u+90,y); pg.wire(ic('SW'),l('1')); o=(u+160,y); pg.wire(l.o,o)
r1=pg.V(R100K,'R5',o[0],y); m=(o[0],y-60); pg.wire(r1.o,m); pg.cg(R22K,'R6',*m,g)
pg.wire(ic('FB'),(u-60,y-20),(u-60,y-60),m)
q=(o[0]+60,y); pg.wire(o,q); pg.wire(q,(q[0],y+20)); pg.pwr('+3V3',q[0],y+20); pg.cg(C22U,'C38',q[0],y,g)
