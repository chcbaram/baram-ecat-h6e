from sch import *
pg=Page('DEVICES',IDS['pages']['DEVICES'])
# ---- CAN1 (기존 보드와 같은 회로)
bx,cy=80,890; g=cy-115; Y=lambda d:cy+d; N='CAN1_'
pg.text(bx,cy+125,'CAN1',20)
pg.dec('+5V',bx+20,Y(15),[(C100N,'C51')],gy=g); pg.dec('+3V3',bx+80,Y(15),[(C100N,'C52')],gy=g)
u=pg.comp('C1852061','U6',bx+325,cy); p,q=bx+280,bx+370
pg.stub(u('TXD'),N+'TX','L',70); pg.stub(u('RXD'),N+'RX','L',70)
pg.wire(u('GND'),(p-15,Y(5)),(p-15,g)); pg.gnd(p-15,g)
pg.wire(u('VCC'),(p-35,Y(-5)),(p-35,Y(55))); pg.pwr('+5V',p-35,Y(55))
pg.wire(u('5'),(q+20,Y(-15)),(q+20,Y(55))); pg.pwr('+3V3',q+20,Y(55)); pg.stub(u('STB'),N+'STB','R',50)
j=pg.comp('C474893','CN4',q+330,Y(-5)); a,b=(q+140,Y(5)),(q+270,Y(-5)); y=Y(-55)
d=pg.comp('C284078','D3',q+80,Y(-65),180); h,l=(d('1')[0],Y(5)),(d('2')[0],Y(-5))
pg.wire(d('1'),h); pg.wire(d('2'),l); pg.wire(d('3'),(d('3')[0],g)); pg.gnd(d('3')[0],g)
pg.wire(u('CANH'),h); pg.wire(h,a); pg.wire(a,j('1'),net=N+'H'); pg.wire(u('CANL'),l); pg.wire(l,b,net=N+'L',at=(q+145,Y(-5))); pg.wire(b,j('2')); pg.wire(j('3'),(q+290,Y(-15)),(q+290,g)); pg.gnd(q+290,g)
r=pg.comp(R120,'R33',q+170,y); s=pg.comp('C3293141','SW3',q+230,y)
pg.wire(a,(q+140,y),r('1')); pg.wire(r('2'),s('1')); pg.wire(s('2'),(q+270,y),b)
# ---- JTAG (BARAM-JTAG 10핀, 기존 보드와 같은 회로)
cx,cy=1060,905; j=pg.comp('C564042','CN3',cx,cy); q=cx+20; g=cy-130; rail=cy+115; Y=lambda d:cy+d
pg.text(cx-45,cy+110,'JTAG',20)
pg.wire(j('1'),(q+40,Y(45)),(q+40,rail)); pg.wire((q+40,rail),(q+40,rail+20)); pg.pwr('+3V3',q+40,rail+20)
XR={'3':(q+80,'R28'),'5':(q+130,'R30'),'6':(q+180,'R31')}; pg.rail(rail,[q+40]+[v[0] for v in XR.values()])
for n,net in(('2','JTAG_TDO'),('3','JTAG_TDI'),('4','JTAG_TCK'),('5','JTAG_TMS'),('6','JTAG_TRST'),('7','DBG_RX'),('8','DBG_TX')):
    e=(q+220,j(n)[1])
    if n in XR: m=(XR[n][0],e[1]); pg.wire(j(n),m); pg.wire(m,e); r=pg.V(R10K,XR[n][1],XR[n][0],rail); pg.wire(r.o,m)
    elif n=='4': m=(q+80,e[1]); pg.wire(j(n),m); pg.wire(m,e); pg.wire(m,(q+80,cy-60)); pg.cg(R10K,'R29',q+80,cy-60,g)
    else: pg.wire(j(n),e)
    pg.port(net,*e,'R')
pg.wire(j('9'),(q+40,Y(-35)),(q+40,Y(-45))); pg.wire(j('10'),(q+40,Y(-45))); pg.wire((q+40,Y(-45)),(q+40,g)); pg.gnd(q+40,g)
pg.wire(j('11'),(cx-15,g)); pg.gnd(cx-15,g); pg.wire(j('12'),(cx-15,Y(75)),(cx-45,Y(75)),(cx-45,g)); pg.gnd(cx-45,g)
# ---- 버튼: 풀업·풀다운은 SoM 에 있다
y,g=480,370; T=y+110
pg.text(80,T,'RESET / BOOT',20)
s=pg.comp('C139797','SW1',150,y-5); pg.wire(s('2'),(210,y)); pg.stub((210,y),'RSTN','R',30); pg.wire(s('3'),(120,g)); pg.gnd(120,g); pg.nc(s,1,4)
s=pg.comp('C139797','SW2',430,y-5); pg.wire(s('2'),(490,y),(490,y+40)); pg.pwr('+3V3',490,y+40); pg.wire(s('4'),(490,y-20)); pg.stub((490,y-20),'BOOT_MODE0','R',30); pg.nc(s,1,3)
# ---- LED
pg.text(760,T,'LED',20)
for x,net,k,rr,ld in((780,'+3V3',LEDG,'R9','LED1'),(920,'LED_RUN',LEDG,'R42','LED2'),(1060,'LED_ERR',LEDR,'R43','LED3')):
    r=pg.V(R1K,rr,x,y+20); d=pg.V(k,ld,x,y-40,a='2' if k==LEDG else '1'); pg.wire(r.o,d('A')); pg.wire(d('K'),(x,g)); pg.gnd(x,g)
    if net=='+3V3': pg.pwr(net,x,y+40); pg.wire((x,y+40),r('1'))
    else: pg.stub((x,y+20),net,'R',30)
# ---- 확장 헤더의 I2C5 풀업
pg.text(1250,T,'I2C5',20); pg.up(R4K7,'R40',1270,y-20,'EXT_L02','+3V3',l=30); pg.up(R4K7,'R41',1420,y-20,'EXT_L03','+3V3',l=30)
# ---- 유저 버튼과 유저 LED (통합 보드와 같은 회로와 번호. 풀업은 SoM 에 없어 여기에 둔다) [사용자]
y,g=190,80; T=y+110
pg.text(80,T,'USER',20)
s=pg.comp('C139797','SW9',150,y-5); r=pg.V(R10K,'R46',230,y+40); pg.pwr('+3V3',230,y+60); pg.wire((230,y+60),r('1')); pg.wire(r.o,(230,y))
pg.wire(s('2'),(230,y)); pg.stub((230,y),'BTN_USER','R',30); pg.wire(s('3'),(120,g)); pg.gnd(120,g); pg.nc(s,1,4)
pg.text(410,T,'USER LED',20)
for x,net,rr,ld in((430,'LED_USER0','R44','LED4'),(570,'LED_USER1','R45','LED5')):
    r=pg.V(R1K,rr,x,y+20); d=pg.V(LEDG,ld,x,y-40,a='2'); pg.wire(r.o,d('A')); pg.wire(d('K'),(x,g)); pg.gnd(x,g); pg.stub((x,y+20),net,'R',30)
