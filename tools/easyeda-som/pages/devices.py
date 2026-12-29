from sch import *
pg=Page('DEVICES',IDS['pages']['DEVICES'])
# ---- ESC EEPROM
cx,cy=260,850; g=cy-90; u=pg.comp('C2688466','U10',cx,cy); p,q=cx-35,cx+35; Y=lambda d:cy+d; t=Y(75)
pg.text(80,cy+130,'ESC EEPROM',20)
for n in(1,2,3,4): pg.wire(u(n),(p-20,u(n)[1]))
for a,b in((15,5),(5,-5),(-5,-15)): pg.wire((p-20,Y(a)),(p-20,Y(b)))
pg.wire((p-20,Y(-15)),(p-20,g)); pg.gnd(p-20,g); pg.dec('+3V3',p-100,Y(15),[(C100N,'C59')],gy=g)
pg.wire(u('VCC'),(q+15,Y(15)),(q+15,t)); pg.wire((q+15,t),(q+15,t+20)); pg.pwr('+3V3',q+15,t+20)
pg.wire(u('WP'),(q+30,Y(5)),(q+30,g)); pg.gnd(q+30,g); pg.rail(t,[q+15,q+65,q+115])
for n,net,x,r_ in(('SCL','EE_SCL',q+65,'R37'),('SDA','EE_SDA',q+115,'R38')):
    y=u(n)[1]; r=pg.V(R4K7,r_,x,t); pg.wire(r.o,(x,y)); pg.wire(u(n),(x,y)); pg.wire((x,y),(q+155,y)); pg.port(net,q+155,y,'R')
# ---- FLASH
cx=830; u=pg.comp('C97521','U11',cx,cy); p,q=cx-50,cx+50
pg.text(p-150,cy+130,'FLASH',20)
r=pg.V(R10K,'R39',p-50,t); pg.pwr('+3V3',p-50,t+20); pg.wire((p-50,t+20),(p-50,t)); m=(p-50,Y(15)); pg.wire(r.o,m); pg.wire(u('CS#'),m); pg.wire(m,(p-90,Y(15))); pg.port('FLASH_CS',p-90,Y(15),'L')
pg.stub(u('DO'),'FLASH_IO1','L',90); pg.stub(u('IO2'),'FLASH_IO2','L',90); pg.wire(u('GND'),(p-20,Y(-15)),(p-20,g)); pg.gnd(p-20,g)
pg.wire(u('VCC'),(q+20,Y(15)),(q+20,t+20)); pg.pwr('+3V3',q+20,t+20)
for n,net in(('IO3','FLASH_IO3'),('CLK','FLASH_CLK'),('DI','FLASH_IO0')): pg.stub(u(n),net,'R',50)
pg.dec('+3V3',q+190,Y(15),[(C100N,'C60')],gy=g)
# ---- MDIO 풀업
def pu(x,y,ref,net): pg.up(R4K7,ref,x,y-60,net,'+3V3',l=40)          # 전원 높이 = y
def pd(x,y,part,ref,net): pg.node(part,ref,x,y,net,gy=y-70,l=40)
pg.text(1250,cy+130,'MDIO',20); pu(1280,cy+95,'R22','MDIO'); pu(1440,cy+95,'R23','MDC')
# ---- PHY 스트랩(LED 핀)과 기준 저항
y=490
pg.text(80,y+100,'PHY0',20); X=[125,305,485]
pd(X[0],y,R4K7,'R13','PHY0_LED1'); pd(X[1],y,R4K7,'R14','PHY0_LED0'); pd(X[2],y,R2K49,'R15','PHY0_RBIAS')
pg.text(675-45,y+100,'PHY1',20); X=[675,855,1035]
pd(X[0],y,R4K7,'R19','PHY1_LED1'); pu(X[1],y+60,'R20','PHY1_LED0'); pd(X[2],y,R2K49,'R21','PHY1_RBIAS')
