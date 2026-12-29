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
# ---- 아랫면 JTAG 패드: 프로젝트 라이브러리의 부품(setup/jtag_lib.js). BOM 에서 뺀다. 순서는 BARAM-JTAG 10핀과 같다. 자리는 pcb/layout.py
JTAG='+3V3 JTAG_TDO JTAG_TDI JTAG_TCK JTAG_TMS JTAG_TRST DBG_RX DBG_TX GND GND'.split()
pg.text(220,255,'J3',20); pg.text(220,230,'JTAG 패드 (아랫면, 1.27 mm 2x5). 집게로 집는 자리라 부품은 없다. 1·2번은 도금 구멍 0.6 mm',12)
j=pg.comp('JTAG_PAD_2x5_P1.27','J3',420,180); j.nobom=True
for n,net in enumerate(JTAG,1): pg.stub(j(n),net,'L' if n%2 else 'R',60)
