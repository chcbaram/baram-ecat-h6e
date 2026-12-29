from sch import *
from nets_som import CONN
pg=Page('CONN',IDS['pages']['CONN'])
def conn(cx,ref):
    """신호는 핀 순서대로 포트로 뺀다. 전원과 GND 핀도 이름이 붙은 포트로 빼서 핀 순서가 그대로 보이게 한다.
    네 모서리 고정 패드(81~84)는 GND. Hirose 는 신호·전원으로 쓰지 말라고 한다"""
    cy=640; j=pg.comp('C294544',ref,cx,cy); m=CONN.get(ref,{}); a,g=cx-10,cy-280
    pg.text(cx-200,cy+275,ref,20); pg.text(cx-200,cy+250,'캐리어 쪽 짝: DF40HC(3.0)-80DS-0.4V(51)  C2858577, 보드 간격 3.0 mm',12)
    for n in range(1,81): pg.stub(j(n),m.get(str(n),'?'),'L' if n<=40 else 'R',60)
    for n in(83,84): pg.wire(j(n),(j(n)[0],g))
    pg.wire((cx-10,g),(cx+10,g)); pg.gnd(cx-10,g)
    t=cy+210; x=cx+220   # 포트 이름 바깥
    for n in(82,81): pg.wire(j(n),(j(n)[0],t))
    pg.wire((cx-10,t),(cx+10,t)); pg.wire((cx+10,t),(x,t)); pg.wire((x,t),(x,g)); pg.gnd(x,g)
conn(420,'J1'); conn(1230,'J2')
# ---- 아랫면 JTAG 패드: 부품이 아니라 PCB 에 직접 그린 패드(pcb/layout.py). 순서는 BARAM-JTAG 10핀과 같다
pg.text(220,250,'JTAG 패드 (아랫면, 1.27 mm 2x5, 부품 없음)',20)
for i,t in enumerate(('1 3V3','2 TDO','3 TDI','4 TCK','5 TMS','6 TRST','7 DBG_RX','8 DBG_TX','9 GND','10 GND')): pg.text(220+130*(i//2),210-25*(i%2),t,12)
