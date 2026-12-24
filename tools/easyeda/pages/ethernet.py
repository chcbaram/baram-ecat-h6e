from sch import *
pg=Page('EtherCAT','033c4640d287d9f7')
def port(x0,P,Y,name,y_pull):
    """P=포트 번호, Y=PHY 번호. y_pull: 황색 LED0 이 액티브 로우(주소 스트랩 풀업)인지"""
    cx,cy=x0+330,960; j=pg.comp('C12074','CN',cx,cy); px=cx-110
    pg.text(x0,cy+110,name,20)
    yA,yK=(f'P{P}_LEDY_A',f'PHY{Y}_LED0') if y_pull else (f'PHY{Y}_LED0',f'P{P}_LEDY_K')
    for n,net in(('6',f'PHY{Y}_RD_N'),('5',f'P{P}_RCT'),('3',f'PHY{Y}_RD_P'),('2',f'PHY{Y}_TD_N'),('4',f'P{P}_TCT'),('1',f'PHY{Y}_TD_P'),('8','SHIELD'),
                 ('9',f'PHY{Y}_LED1'),('10',f'P{P}_LEDG_K'),('12',yA),('11',yK)): pg.stub(j(n),net,'L',50)
    pg.nc(j,7)
    b=cx+140; pg.wire(j('SH1'),(b,cy-60)); pg.wire(j('SH2'),(b,cy-80),(b,cy-60)); r=(b+40,cy-60); r2=(b+100,cy-60)
    pg.wire((b,cy-60),r); pg.wire(r,r2); g=cy-140
    c=pg.comp(C1N2KV,'C',b+40,cy-95,270); pg.wire(r,c('1')); pg.wire(c('2'),(b+40,g)); pg.gnd(b+40,g)
    m=pg.comp(R1M,'R',b+100,cy-95,270); pg.wire(r2,(b+100,cy-75)); pg.wire(m('2'),(b+100,g)); pg.gnd(b+100,g)
    pg.stub(r2,'SHIELD','R',30)
    X=[x0+20+180*i for i in range(4)]; y=690
    pg.pd(C10N,X[0],y,f'P{P}_RCT',k='C'); pg.pd(C10N,X[1],y,f'P{P}_TCT',k='C'); pg.pd(R330,X[2],y,f'P{P}_LEDG_K')
    if y_pull: pg.pu(R330,X[3],y-70,yA)
    else: pg.pd(R330,X[3],y,yK)
    y=500
    pg.pd(R4K7,X[0],y,f'PHY{Y}_LED1')
    if y_pull: pg.pu(R4K7,X[1],y-70,f'PHY{Y}_LED0')
    else: pg.pd(R4K7,X[1],y,f'PHY{Y}_LED0')
    pg.pd(R2K49,X[2],y,f'PHY{Y}_RBIAS')
    return X
X=port(60,0,0,'P0 (IN)',False)
port(870,1,1,'P1 (OUT)',True)
pg.pu(R4K7,X[0],250,'MDIO'); pg.pu(R4K7,X[1],250,'MDC')
