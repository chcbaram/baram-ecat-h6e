from sch import *
pg=Page('EXT-IO','b48d46a13dcfd090')
def hdr(cx,title,pre):
    cy=775; j=pg.comp('C22465944','CN',cx,cy); g=cy-145; p,q=cx-30,cx+30
    pg.text(cx-200,cy+155,title,20)
    pg.wire(j(1),(p-20,cy+95),(p-20,cy+125)); pg.pwr('+5V',p-20,cy+125); pg.wire(j(2),(q+20,cy+95),(q+20,cy+125)); pg.pwr('+3V3',q+20,cy+125)
    pg.wire(j(3),(p-190,cy+85),(p-190,g)); pg.gnd(p-190,g); pg.wire(j(4),(q+190,cy+85),(q+190,g)); pg.gnd(q+190,g)
    pg.wire(j(39),(p-20,cy-95),(p-20,g)); pg.gnd(p-20,g); pg.wire(j(40),(q+20,cy-95),(q+20,g)); pg.gnd(q+20,g)
    for n in range(5,39): pg.stub(j(n),f'{pre}{n-5:02d}','L' if n%2 else 'R',60)
    pg.dec('+5V',cx-150,cy-255,[C10U,C100N],step=60); pg.dec('+3V3',cx+90,cy-255,[C10U,C100N],step=60)
hdr(420,'EXT-L','EXT_L'); hdr(1230,'EXT-R','EXT_R')
