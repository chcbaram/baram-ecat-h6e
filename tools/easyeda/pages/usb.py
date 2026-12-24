from sch import *
pg=Page('USB','9a9bc1b3f38797dc')
def usb(cx,cy,title,vb,dn,dp):
    j=pg.comp('C165948','USB',cx,cy,0,True); X=cx+35; g=cy-130; Y=lambda d:cy+d
    pg.text(cx-55,cy+110,title,20)
    pg.wire(j('A1B12'),(X+10,Y(55)),(X+10,Y(-55))); pg.wire(j('B1A12'),(X+10,Y(-55))); pg.wire((X+10,Y(-55)),(X+10,g)); pg.gnd(X+10,g)
    pg.wire(j('A4B9'),(X+20,Y(45))); pg.wire(j('B4A9'),(X+20,Y(-45)),(X+20,Y(45))); pg.wire((X+20,Y(45)),(X+160,Y(45))); pg.wire((X+160,Y(45)),(X+160,Y(65))); pg.pwr(vb,X+160,Y(65))
    pg.wire(j('A7'),(X+30,Y(-5)),(X+30,Y(15))); pg.wire(j('B7'),(X+30,Y(15)))
    pg.wire(j('B6'),(X+40,Y(-15)),(X+40,Y(5))); pg.wire(j('A6'),(X+40,Y(5)))
    d=pg.comp('C2827654','D',X+210,Y(5),180)
    pg.wire((X+30,Y(15)),d('4')); pg.wire((X+40,Y(5)),(X+130,Y(5)),(X+130,Y(-5)),d('6')); pg.wire(d('5'),(X+160,Y(5)),(X+160,Y(45)))
    pg.stub(d('3'),dn,'R',50); pg.stub(d('1'),dp,'R',50); pg.wire(d('2'),(X+270,Y(5)),(X+270,g)); pg.gnd(X+270,g)
    for pin,x in(('A5',X+100),('B5',X+60)):
        r=pg.comp(R5K1,'R',x,cy-85,270); pg.wire(j(pin),(x,j(pin)[1]),r('1')); pg.wire(r('2'),(x,g)); pg.gnd(x,g)
    b=cx-55; ys=[-25,-35,-45,-55]
    for n,y in zip('4321',ys): pg.wire(j(n),(b,Y(y)))
    for a,c in zip(ys,ys[1:]): pg.wire((b,Y(a)),(b,Y(c)))
    pg.wire((b,Y(-55)),(b,g)); pg.gnd(b,g); pg.nc(j,'A8','B8')
usb(200,905,'USB0','USB0_VBUS','USB0_DN','USB0_DP')
usb(200,475,'DEBUG','DBG_VBUS','DBG_DN','DBG_DP')
# ---- CH343P
cx,cy=1130,905; u=pg.comp('C2846043','U',cx,cy); px=cx-55; g=cy-130; Y=lambda d:cy+d
pg.wire(u('VIO'),(px-20,Y(35)),(px-20,Y(75))); pg.pwr('+3V3',px-20,Y(75))
pg.wire(u('VDD5'),(px-70,Y(15)),(px-70,Y(75))); pg.pwr('DBG_VBUS',px-70,Y(75))
pg.wire(u('GND'),(px-150,Y(25)),(px-150,g)); pg.gnd(px-150,g)
for n,net in(('TXD','UART14_RX'),('RXD','UART14_TX'),('V3','CH_V3'),('UD+','DBG_DP'),('UD-','DBG_DN')): pg.stub(u(n),net,'L')
pg.wire(u('EP'),(cx,Y(65)),(cx+75,Y(65)),(cx+75,g)); pg.gnd(cx+75,g); pg.stub(u('VBUS'),'DBG_VBUS','R')
pg.nc(u,10,11,12,13,14,15,16)
pg.dec('DBG_VBUS',1390,Y(0),[C1U,C100N],gy=g); pg.dec('+3V3',1490,Y(0),[C100N],gy=g); pg.dec('CH_V3',1560,Y(0),[C100N],gy=g)
# ---- JTAG (BARAM-JTAG 10핀)
cx,cy=1010,475; j=pg.comp('C564042','CN',cx,cy); q=cx+20; g=cy-130; Y=lambda d:cy+d; rail=Y(135)
pg.text(cx-45,cy+110,'JTAG',20)
pg.wire(j('1'),(q+40,Y(45)),(q+40,rail)); pg.wire((q+40,rail),(q+40,rail+20)); pg.pwr('+3V3',q+40,rail+20)
XR={'3':q+80,'5':q+130,'6':q+180}; pg.rail(rail,[q+40]+list(XR.values()))
for n,net in(('2','JTAG_TDO'),('3','JTAG_TDI'),('4','JTAG_TCK'),('5','JTAG_TMS'),('6','JTAG_TRST'),('7','DBG_RX'),('8','DBG_TX')):
    e=(q+220,j(n)[1])
    if n in XR:
        m=(XR[n],e[1]); pg.wire(j(n),m); pg.wire(m,e); r=pg.comp(R10K,'R',XR[n],rail-30,270); pg.wire((XR[n],rail),r('1')); pg.wire(r('2'),m)
    elif n=='4':
        m=(q+80,e[1]); pg.wire(j(n),m); pg.wire(m,e); r=pg.comp(R10K,'R',q+80,cy-80,270); pg.wire(m,r('1')); pg.wire(r('2'),(q+80,g)); pg.gnd(q+80,g)
    else: pg.wire(j(n),e)
    pg.port(net,*e,'R')
pg.wire(j('9'),(q+40,Y(-35)),(q+40,Y(-45))); pg.wire(j('10'),(q+40,Y(-45))); pg.wire((q+40,Y(-45)),(q+40,g)); pg.gnd(q+40,g)
pg.wire(j('11'),(cx-15,g)); pg.gnd(cx-15,g); pg.wire(j('12'),(cx-15,Y(75)),(cx-45,Y(75)),(cx-45,g)); pg.gnd(cx-45,g)
nref('R')   # R32(CH343P TXD 직렬 1k)는 UART 를 나누면서 뺐다. 뒤 번호가 밀리지 않게 비워 둔다
