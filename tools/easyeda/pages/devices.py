from sch import *
pg=Page('DEVICES','8cb25d299b751c71')
# ---- ESC EEPROM
cx,cy=260,905; g=cy-90; u=pg.comp('C2688466','U',cx,cy); p,q=cx-35,cx+35; Y=lambda d:cy+d
pg.text(80,cy+130,'ESC EEPROM',20)
for n in(1,2,3,4): pg.wire(u(n),(p-20,u(n)[1]))
for a,b in((15,5),(5,-5),(-5,-15)): pg.wire((p-20,Y(a)),(p-20,Y(b)))
pg.wire((p-20,Y(-15)),(p-20,g)); pg.gnd(p-20,g); pg.dec('+3V3',p-100,Y(15),[C100N],gy=g)
t=Y(75); pg.wire(u('VCC'),(q+15,Y(15)),(q+15,t)); pg.wire((q+15,t),(q+15,t+20)); pg.pwr('+3V3',q+15,t+20)
pg.wire(u('WP'),(q+30,Y(5)),(q+30,g)); pg.gnd(q+30,g); pg.rail(t,[q+15,q+65,q+115])
for n,net,x in(('SCL','EE_SCL',q+65),('SDA','EE_SDA',q+115)):
    y=u(n)[1]; r=pg.comp(R4K7,'R',x,t-20,270); pg.wire(r('2'),(x,y)); pg.wire(u(n),(x,y)); pg.wire((x,y),(q+155,y)); pg.port(net,q+155,y,'R')
# ---- FLASH
cx=830; u=pg.comp('C97521','U',cx,cy); p,q=cx-50,cx+50
pg.text(p-150,cy+130,'FLASH',20)
r=pg.comp(R10K,'R',p-50,t-20,270); pg.pwr('+3V3',p-50,t+20); pg.wire((p-50,t+20),r('1')); m=(p-50,Y(15)); pg.wire(r('2'),m); pg.wire(u('CS#'),m); pg.wire(m,(p-90,Y(15))); pg.port('FLASH_CS',p-90,Y(15),'L')
pg.stub(u('DO'),'FLASH_IO1','L',90); pg.stub(u('IO2'),'FLASH_IO2','L',90); pg.wire(u('GND'),(p-20,Y(-15)),(p-20,g)); pg.gnd(p-20,g)
pg.wire(u('VCC'),(q+20,Y(15)),(q+20,t+20)); pg.pwr('+3V3',q+20,t+20)
for n,net in(('IO3','FLASH_IO3'),('CLK','FLASH_CLK'),('DI','FLASH_IO0')): pg.stub(u(n),net,'R',50)
pg.dec('+3V3',q+190,Y(15),[C100N],gy=g)
# ---- QWIIC
pg.text(1150,cy+130,'QWIIC',20)
def qw(cx,pull):
    j=pg.comp('C160390','CN',cx-5,cy-5,0,True); a=cx+15; b=a+15; v=b+15
    pg.wire(j('1'),(b,Y(15))); pg.wire((b,Y(15)),(b,Y(-25))); pg.wire(j('0'),(b,Y(-25))); pg.wire((b,Y(-25)),(b,g)); pg.gnd(b,g)
    pg.wire(j('2'),(v,Y(5)),(v,t)); pg.wire((v,t),(v,t+20)); pg.pwr('+3V3',v,t+20)
    if not pull:
        pg.stub(j('3'),'QWIIC_SDA','R',50); pg.stub(j('4'),'QWIIC_SCL','R',50); return
    pg.rail(t,[v,v+50,v+100])
    for n,net,x in(('3','QWIIC_SDA',v+50),('4','QWIIC_SCL',v+100)):
        y=j(n)[1]; r=pg.comp(R4K7,'R',x,t-20,270); pg.wire(r('2'),(x,y)); pg.wire(j(n),(x,y)); pg.wire((x,y),(v+140,y)); pg.port(net,v+140,y,'R')
qw(1170,True); qw(1490,False)
# ---- ID / CFG 스위치
def dip(ox,sy,title,pre):
    sx=ox+300; s=pg.comp('C3293144','SW',sx,sy); ax=ox+185; ay=sy+100
    pg.text(ox,sy+190,title,20)
    a=pg.comp('C29718','RN',ax,ay,270); top=ay+55; xs=[a(n)[0] for n in(1,2,3,4)]
    for n in(1,2,3,4): pg.wire(a(n),(a(n)[0],top))
    pg.rail(top,xs); pg.wire((xs[0],top),(xs[0],top+20)); pg.pwr('+3V3',xs[0],top+20)
    for i,(rp,sp) in enumerate(((8,1),(7,2),(6,3),(5,4))):
        y=s(sp)[1]; m=(a(rp)[0],y); pg.wire(a(rp),m); pg.wire(m,s(sp)); pg.wire(m,(ox+130,y)); pg.port(f'{pre}{i}',ox+130,y,'L')
    b=sx+50; ys=[s(n)[1] for n in(8,7,6,5)]
    for n,y in zip((8,7,6,5),ys): pg.wire(s(n),(b,y))
    for c,d in zip(ys,ys[1:]): pg.wire((b,c),(b,d))
    pg.wire((b,ys[-1]),(b,sy-60)); pg.gnd(b,sy-60)
dip(80,420,'ID','ID'); dip(640,420,'CFG','CFG')
# ---- LED
pg.text(1110,610,'LED',20)
for i,(net,led) in enumerate((('LED_RUN','C2297'),('LED_ERR','C84256'),('LED_USER0','C2296'),('LED_USER1','C2296'))):
    x=1120+130*i; y=520; r=pg.comp(R1K,'R',x,y-30,270); pg.wire((x,y),r('1')); pg.stub((x,y),net,'R',30)
    d=pg.comp(led,'LED',x,y-90,90); pg.wire(r('2'),d('A')); pg.wire(d('K'),(x,360)); pg.gnd(x,360)
