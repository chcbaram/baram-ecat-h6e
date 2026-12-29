from sch import *
pg=Page('ETHERCAT',IDS['pages']['ETHERCAT'])
def port(x0,P,name,cn,R):
    """기존 보드와 같은 회로. LED 핀의 스트랩 저항은 SoM 에 있다. P1 의 LED0 은 액티브 로우(주소 스트랩 풀업)"""
    cx,cy=x0+330,940; j=pg.comp('C12074',cn,cx,cy); pg.text(x0,cy+110,name,20); low=P==1
    yA,yK=('P1_LEDY_A','PHY1_LED0') if low else ('PHY0_LED0','P0_LEDY_K')
    for n,net in(('6',f'PHY{P}_RD_N'),('5',f'P{P}_RCT'),('3',f'PHY{P}_RD_P'),('2',f'PHY{P}_TD_N'),('4',f'P{P}_TCT'),('1',f'PHY{P}_TD_P'),('8','SHIELD'),
                 ('9',f'PHY{P}_LED1'),('10',f'P{P}_LEDG_K'),('12',yA),('11',yK)): pg.stub(j(n),net,'L',50)
    pg.nc(j,7); b=cx+140; r=(b,cy-60); pg.wire(j('SH1'),r); pg.wire(j('SH2'),(b,cy-80),r); pg.stub(r,'SHIELD','R',40)
    y=640; X=[x0+20+180*i for i in range(4)]
    for x,k,ref,net in((X[0],C10N,R[0],f'P{P}_RCT'),(X[1],C10N,R[1],f'P{P}_TCT'),(X[2],R330,R[2],f'P{P}_LEDG_K')): pg.node(k,ref,x,y,net,gy=y-70,l=40)
    if low: pg.up(R330,R[3],X[3],y-40,yA,'+3V3',l=40)
    else: pg.node(R330,R[3],X[3],y,yK,gy=y-70,l=40)
port(60,0,'P0 (IN)','CN1',('C42','C43','R11','R12')); port(870,1,'P1 (OUT)','CN2',('C45','C46','R17','R18'))
# ---- 실드: 두 커넥터가 함께 쓴다
y=400; pg.text(60,y+70,'SHIELD',20); a,b=80,140; pg.rail(y,[a,b]); pg.cg(C1N2KV,'C41',a,y,y-70); pg.cg(R1M,'R10',b,y,y-70); pg.stub((b,y),'SHIELD','R',40)
