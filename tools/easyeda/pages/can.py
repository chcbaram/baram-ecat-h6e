from sch import *
pg=Page('CAN','ee5a51ddde47f334')
def can(bx,cy,n):
    g=cy-115; Y=lambda d:cy+d; N=f'CAN{n}_'
    pg.text(bx,cy+95,f'CAN{n}',20)
    pg.dec('+5V',bx,Y(15),[C100N],gy=g); pg.dec('+3V3',bx+60,Y(15),[C100N],gy=g)
    u=pg.comp('C1852061','U',bx+305,cy); p,q=bx+260,bx+350
    pg.stub(u('TXD'),N+'TX','L',70); pg.stub(u('RXD'),N+'RX','L',70)
    pg.wire(u('GND'),(p-15,Y(5)),(p-15,g)); pg.gnd(p-15,g)
    pg.wire(u('VCC'),(p-35,Y(-5)),(p-35,Y(55))); pg.pwr('+5V',p-35,Y(55))
    pg.wire(u('5'),(q+20,Y(-15)),(q+20,Y(55))); pg.pwr('+3V3',q+20,Y(55)); pg.stub(u('STB'),N+'STB','R',50)
    j=pg.comp('C474893','CN',q+330,Y(-5)); a,b=(q+140,Y(5)),(q+270,Y(-5)); y=Y(-55)
    # TVS: 1 CANH, 2 CANL, 3 GND (PCB 에서는 단자 → TVS → 트랜시버 순서로 지난다)
    d=pg.comp('C284078',f'D{n+2}',q+80,Y(-65),180); h,l=(d('1')[0],Y(5)),(d('2')[0],Y(-5))
    pg.wire(d('1'),h); pg.wire(d('2'),l); pg.wire(d('3'),(d('3')[0],g)); pg.gnd(d('3')[0],g)
    pg.wire(u('CANH'),h); pg.wire(h,a); pg.wire(a,j('1'),net=N+'H'); pg.wire(u('CANL'),l); pg.wire(l,b,net=N+'L'); pg.wire(b,j('2')); pg.wire(j('3'),(q+290,Y(-15)),(q+290,g)); pg.gnd(q+290,g)
    r=pg.comp(R120,'R',q+170,y); s=pg.comp('C3293141','SW',q+230,y)
    pg.wire(a,(q+140,y),r('1')); pg.wire(r('2'),s('1')); pg.wire(s('2'),(q+270,y),b)
can(80,905,1); can(890,905,2); can(80,505,3); can(890,505,4)
