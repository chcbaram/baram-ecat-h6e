# -*- coding: utf-8 -*-
"""아랫면(꽂았을 때 보이는 면) 실크 그림. 라벨처럼 구역을 나눠 앞면처럼 보이게 한다. 단위 mm, (u,v)는 아래에서 본 좌표(오른쪽 +u = -x, 위 +v).
IMG = {이름: 닫힌 윤곽들}. EasyEDA 는 안쪽 윤곽이 바깥과 반대로 돌아야 구멍으로 뚫는다(같은 방향이면 메워진다). 뚫을 모양은 cut() 으로 뒤집는다. 덩어리마다 EasyEDA 그림 하나라서 따로 옮길 수 있다.
python3 pcb/backsilk.py -> 간격 검사와 미리보기 build/back.png"""
import json,math,os,sys
sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
import board as K
FONT={l.split()[0]:l.split()[1:] for l in '''A 01110 10001 10001 11111 10001 10001 10001
B 11110 10001 10001 11110 10001 10001 11110
C 01110 10001 10000 10000 10000 10001 01110
D 11110 10001 10001 10001 10001 10001 11110
E 11111 10000 10000 11110 10000 10000 11111
F 11111 10000 10000 11110 10000 10000 10000
G 01110 10001 10000 10111 10001 10001 01110
H 10001 10001 10001 11111 10001 10001 10001
I 111 010 010 010 010 010 111
J 00111 00010 00010 00010 00010 10010 01100
L 10000 10000 10000 10000 10000 10000 11111
M 10001 11011 10101 10101 10001 10001 10001
N 10001 11001 10101 10101 10011 10001 10001
O 01110 10001 10001 10001 10001 10001 01110
P 11110 10001 10001 11110 10000 10000 10000
R 11110 10001 10001 11110 10100 10010 10001
S 01111 10000 10000 01110 00001 00001 11110
T 11111 00100 00100 00100 00100 00100 00100
U 10001 10001 10001 10001 10001 10001 01110
V 10001 10001 10001 10001 10001 01010 00100
W 10001 10001 10001 10101 10101 11011 10001
Y 10001 10001 01010 00100 00100 00100 00100
e 00000 00000 01110 10001 11111 10000 01110
h 10000 10000 10110 11001 10001 10001 10001
o 00000 00000 01110 10001 10001 10001 01110
r 0000 0000 1011 1100 1000 1000 1000
t 0100 0100 1111 0100 0100 0101 0010
x 00000 00000 10001 01010 00100 01010 10001
z 00000 00000 11111 00010 00100 01000 11111
0 01110 10001 10011 10101 11001 10001 01110
1 010 110 010 010 010 010 111
2 01110 10001 00001 00110 01000 10000 11111
3 11110 00001 00001 01110 00001 00001 11110
4 00010 00110 01010 10010 11111 00010 00010
6 01110 10000 10000 11110 10001 10001 01110
8 01110 10001 10001 01110 10001 10001 01110
- 0000 0000 0000 1111 0000 0000 0000
+ 00000 00100 00100 11111 00100 00100 00000
. 0 0 0 0 0 0 1'''.split('\n')}
def trace(cells):   # 칸 모임 -> 바깥·안쪽 윤곽(격자 꼭짓점). 모서리만 닿은 칸은 따로 돈다
    E={}
    for i,j in cells:
        for n,a,b in(((i,j-1),(i,j),(i+1,j)),((i+1,j),(i+1,j),(i+1,j+1)),((i,j+1),(i+1,j+1),(i,j+1)),((i-1,j),(i,j+1),(i,j))):
            if n not in cells: E.setdefault(a,[]).append(b)
    out=[]
    while E:
        s=next(iter(E)); p=[s]; c=E[s].pop(); d=(c[0]-s[0],c[1]-s[1])
        if not E[s]: del E[s]
        while c!=s:
            p.append(c); L=E[c]; n=max(L,key=lambda q:d[0]*(q[1]-c[1])-d[1]*(q[0]-c[0])); L.remove(n)   # 안쪽으로 도는 쪽
            if not L: del E[c]
            d=(n[0]-c[0],n[1]-c[1]); c=n
        out.append([b for a,b,c in zip(p[-1:]+p[:-1],p,p[1:]+p[:1]) if (b[0]-a[0])*(c[1]-b[1])!=(b[1]-a[1])*(c[0]-b[0])])
    return out
def tw(s,p): return (sum((2 if c==' ' else len(FONT[c][0]))+1 for c in s)-1)*p
def text(s,u,v,p,al='l'):   # u 왼쪽 끝(l)·가운데(c)·오른쪽 끝(r), v 글자 가운데 높이, p 칸 크기(획 굵기). 높이는 7p
    u-={'l':0,'c':tw(s,p)/2,'r':tw(s,p)}[al]; o=[]
    for c in s:
        if c==' ': u+=3*p; continue
        g=FONT[c]; o+=[[(u+i*p,v+3.5*p-j*p) for i,j in q] for q in trace({(i,j) for j,r in enumerate(g) for i,x in enumerate(r) if x=='1'})]; u+=(len(g[0])+1)*p
    return o
def arc(u,v,r,a,b,n=12): return [(u+r*math.cos(math.radians(a+(b-a)*k/n)),v+r*math.sin(math.radians(a+(b-a)*k/n))) for k in range(n+1)]
def circ(u,v,r): return [arc(u,v,r,360,0,72)[:-1]]
def rect(a,b,c,d,r=(0,0,0,0)):   # 왼쪽, 아래, 오른쪽, 위, 모서리 반지름(왼위, 오른위, 오른아래, 왼아래)
    if not isinstance(r,tuple): r=(r,)*4
    f=lambda u,v,k,s:arc(u,v,k,s,s-90) if k else [(u,v)]
    return [f(a+r[0],d-r[0],r[0],180)+f(c-r[1],d-r[1],r[1],90)+f(c-r[2],b+r[2],r[2],0)+f(a+r[3],b+r[3],r[3],270)]
def shadow(a,b,c,d,r,k):   # 둥근 네모(왼쪽, 아래, 오른쪽, 위)를 오른쪽 아래로 k 만큼 민 그림자에서 원래 네모를 뺀 모양
    t=math.sqrt((r*r-k*k/2)/2); p,q=(math.degrees(math.atan2(t+i*k/2,t-i*k/2)) for i in(1,-1)); f=lambda x,y,s,e:arc(x,y,r,s,e,16)
    return [f(c-r+k,d-r-k,p,0)+f(c-r+k,b+r-k,0,-90)+f(a+r+k,b+r-k,-90,q-180)+f(a+r,b+r,p-180,-90)+f(c-r,b+r,-90,0)+f(c-r,d-r,0,q)]
def cut(P): return [q[::-1] for q in P]   # 뚫기. 채우는 모양은 시계 방향, 뚫는 모양은 반대
def logo(u,v,w):   # 왼쪽 위, 길이. 원본은 아래에서 위로 읽는 방향이라 시계 방향으로 90도 돌린다
    L=[]
    for path in json.load(open(K.H+'/logo.json'))['src']:
        for sub in path.split('M')[1:]:
            q=[float(a) for a in sub.replace('L',' ').replace('Z',' ').split()]; L.append([(-y,-x) for x,y in zip(q[0::2],q[1::2])])
    x0=min(p[0] for a in L for p in a); y1=max(p[1] for a in L for p in a); k=w/(max(p[0] for a in L for p in a)-x0); return [[(u+(x-x0)*k,v-(y1-y)*k) for x,y in a] for a in L]
# ---- 그림. 띠 두 개의 양 끝과 글자 왼쪽 끝을 맞춘다
import layout as Y
EX,EY=K.EX,K.EY; HU,HV=EX-K.HOLE['inset'],EY-K.HOLE['inset']; M=.2; JU,JV=-Y.JX,Y.JY
TOP=EY-M
# 로고·선·이름·사양 묶음과 둥근 테두리(사용자가 넣음)는 보드 한가운데에 둔다. 테두리는 layout.py 가 EasyEDA 네모로 만든다: 폭, 높이, 모서리, 선 굵기
BOX=(26.505,18.105,2.0,.254); SH=.7   # SH: 테두리 그림자 두께(오른쪽, 아래)
R1,PH,PG=11.7,2.1,.5; L0=-R1; LW=R1-L0; LH=LW*.232561; NP=LW/tw('BARAM-H6E-SOM',1); NH=7*NP; G1,G2,G3=1.2,1.1,1.2   # 이름은 로고와 같은 폭. 간격: 로고-선, 선-이름, 이름-사양
BH=LH+G1+.2+G2+NH+G3+2*PH+PG; Y0=BH/2; Y1=Y0-LH-G1; YN=Y1-.2-G2-NH/2; Y2=YN-NH/2-G3
IMG={
 'corner':[[(-12.65,TOP-.45),(-12.65+2.2,TOP-.45),(-12.65,TOP-.45-2.2)]],   # 방향 표시: 왼쪽 위 구멍 옆의 채운 직각삼각형. 캐리어 윗면의 같은 구석에도 넣는다
 'logo':logo(L0,Y0,LW),
 'line':rect(L0,Y1-.2,R1,Y1),
 'name':text('BARAM-H6E-SOM',L0,YN,NP),
 'jtag':rect(JU-1.435,JV-3.35,JU+1.435,JV+3.6,.3)+cut(rect(JU-1.285,JV-3.2,JU+1.285,JV+3.2,.15))   # 굵은 변이 1번. 핀마다 한 글자씩, 테두리 아래에 패드와 같은 배열로. JTAG 도 같은 배열로 위에
        +[q for i,s in enumerate('VO IC MN RT GG'.split()) for k,c in enumerate(s) for q in text(c,JU+(k-.5)*1.27,JV-4.4-i*1.27,.15,'c')]
        +[q for i,s in enumerate(('JT','AG')) for k,c in enumerate(s) for q in text(c,JU+(k-.5)*1.27,JV+5.92-i*1.27,.15,'c')]}
for i,(a,b) in enumerate((('MCU','HPM6E8Y 2x600MHz'),('NET','EtherCAT 2-PORT'))):
    v=Y2-PH/2-i*(PH+PG); IMG['spec%d'%(i+1)]=rect(L0,v-PH/2,L0+4.2,v+PH/2,.25)+cut(text(a,L0+2.1,v,.2,'c'))+text(b,R1-tw('HPM6E8Y 2x600MHz',.2),v,.2)
def ring():   # 둥근 테두리(검사와 미리보기용)
    w,h,r,t=BOX; f=lambda k:rect(-w/2-k,-h/2-k,w/2+k,h/2+k,r+k); return f(t/2)+cut(f(-t/2))
_w,_h=BOX[0]/2+BOX[3]/2-.05,BOX[1]/2+BOX[3]/2-.05; IMG['shadow']=shadow(-_w,-_h,_w,_h,BOX[2]+BOX[3]/2-.05,SH+.05)   # 테두리 선과 0.05 겹쳐 틈이 없게 한다
bb=lambda P:(min(p[0] for q in P for p in q),min(p[1] for q in P for p in q),max(p[0] for q in P for p in q),max(p[1] for q in P for p in q))
def images(out,mil):   # place.py 용: [x, y, 가로, 세로, 회전, 층, 이름, 윤곽]. 아랫면 그림은 EasyEDA 가 뒤집고, 기준점은 x 가 큰 쪽 위
    R=[]
    for n,P in IMG.items(): a,b,c,d=bb(P); R.append([*out(-a,d),mil(c-a),mil(d-b),0,4,n,[[v for k,p in enumerate(q) for v in((round(p[0]/.00254,2),round(p[1]/.00254,2)) if k!=1 else ('L',round(p[0]/.00254,2),round(p[1]/.00254,2)))] for q in P]])
    return R
def mask(Z):   # EasyEDA 와 같은 규칙(감긴 수가 0 이 아니면 채움)으로 그린다
    import numpy as np
    from PIL import Image,ImageDraw
    m=np.zeros((int(K.HT*Z),int(K.W*Z)),bool)
    for P in [*IMG.values(),ring()]:
        t=np.zeros(m.shape,int)
        for q in P: o=Image.new('1',m.shape[::-1]); ImageDraw.Draw(o).polygon([((u+EX)*Z,(EY-v)*Z) for u,v in q],fill=1); t+=np.array(o)*(1 if sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(q,q[1:]+q[:1]))<0 else -1)
        m|=t!=0
    return Image.fromarray(m)
def check():
    n=0; B={k:bb(P) for k,P in IMG.items()}; N=list(B)
    b=bb(ring()); inn=[v+(BOX[3] if k<2 else -BOX[3]) for k,v in enumerate(b)]
    sh=B.pop('shadow'); N.remove('shadow')
    if B['jtag'][0]-sh[2]<.25: n+=1; print('그림자와 JTAG 사이 0.25 미만')
    for k,x in B.items():   # 테두리 안쪽이거나 바깥쪽이어야 한다
        if not(x[0]>inn[0]+.25 and x[1]>inn[1]+.25 and x[2]<inn[2]-.25 and x[3]<inn[3]-.25) and min(min(x[2],b[2])-max(x[0],b[0]),min(x[3],b[3])-max(x[1],b[1]))>-.25: n+=1; print('테두리에 가까움',k)
    for i,a in enumerate(N):
        x=B[a]
        if x[0]<-EX+.19 or x[1]<-EY+.19 or x[2]>EX-.19 or x[3]>EY-.19: n+=1; print('외곽에 가까움',a,x)
        for b in N[i+1:]:
            y=B[b]; o=min(min(x[2],y[2])-max(x[0],y[0]),min(x[3],y[3])-max(x[1],y[1]))
            if o>-.25: n+=1; print('덩어리 사이 0.25 미만',a,b,round(-o,2))
    import numpy as np
    m=np.array(mask(40)); yy,xx=np.nonzero(m); u,v=xx/40-EX,EY-yy/40
    for t,cx,cy,r in [('구멍',-x,y,K.HOLE['pad']/2) for x,y in Y.HOLES]+[('JTAG '+j[0],-j[1],j[2],j[3]/2) for j in Y.JPAD]:
        g=np.hypot(u-cx,v-cy).min()-r
        # M2 링 둘레는 설계 0.12(레지스트 열림은 0.05), 격자 오차를 뺀 값
        if g<(.07 if t=='구멍' else .095): n+=1; print('패드에 가까움',t,round(float(g),3))
    print('아랫면 실크 문제',n); return n
def preview(f,Z=34):
    from PIL import Image,ImageDraw
    m=mask(Z); q=lambda u,v:((u+EX)*Z,(EY-v)*Z); base,gold=(104,58,140),(222,183,92); im=Image.new('RGB',m.size,(255,255,255)); d=ImageDraw.Draw(im); d.rounded_rectangle([0,0,im.width-1,im.height-1],radius=K.CORNER*Z,fill=base)
    if os.path.exists(K.B+'routes_final.json'):
        R=json.load(open(K.B+'routes_final.json'))
        for a in R['segs']:
            if a[1]==2: d.line([*q(-a[2],a[3]),*q(-a[4],a[5])],fill=(116,70,153),width=max(1,round(a[6]*Z)))
        for v in R['vias']: x,y=q(-v[1],v[2]); r=v[4]/2*Z; d.ellipse((x-r,y-r,x+r,y+r),fill=(122,77,158))
    im.paste((244,243,238),(0,0),m)
    for x,y,D,h in [(x,y,K.HOLE['pad'],K.HOLE['d']) for x,y in Y.HOLES]+[(j[1],j[2],j[3],j[5]) for j in Y.JPAD]:
        for r,c in((D/2+.05,base),(D/2,gold),(h/2,(255,255,255))):
            if r: a,b=q(-x,y); d.ellipse((a-r*Z,b-r*Z,a+r*Z,b+r*Z),fill=c)
    im.save(f)
if __name__=='__main__': check(); preview(K.B+'back.png'); print({k:len(P) for k,P in IMG.items()})
