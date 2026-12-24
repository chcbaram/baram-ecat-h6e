"""PCB 배치 초안. 좌표는 핸드오프 4장과 같은 mm (원점 = 좌우 중심, y 39 가 뒤쪽 RJ45 변, -51 이 앞쪽 CAN 변. 68.58 x 90 mm).
사용: python3 place.py  -> 겹침/외곽 검사, build/place.json, build/place.png(미리보기)
이후 build/pcb_apply.js 를 EasyEDA 에서 실행(invoke codeFile). 잠긴(Lock) 부품은 옮기지 않는다.
이 파일의 좌표는 뒤쪽(RJ45)이 위인 세로 방향이고, EasyEDA 에는 반시계 90° 돌려 가로로 놓는다: RJ45 가 왼쪽, CAN 이 오른쪽,
EXT-R/JTAG 이 위, EXT-L/QWIIC 이 아래. 가로 화면에서 바로 읽히는 글자는 여기서 rot=270(N)."""
import json,os,math,sys
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); B=R+'/build/'; sys.path.insert(0,R)
from doc6 import SIG
MCU={n:p for p,n in SIG.items()}   # 신호 -> MCU 핀 이름
PARTS={p['ref']:p for p in json.load(open(B+'pcb_parts.json'))}
W,H=68.58,90; X0,Y1=-W/2,39.0   # 폭 2700 mil: 헤더 중심 간격 63.5 mm 에서 헤더 몸체가 옆 가장자리와 맞는다
E=W/2
N=270; ROT=90
def out(x,y): return round((Y1-y)/.0254,4),round((x-E)/.0254,4)   # 세로 mm -> EasyEDA mil (원점 왼쪽 위)
pos={}   # ref -> (x,y,rot)
txt=[]   # (text,x,y,size mm,line mm,rot,layer)  중심 기준
box=[]   # (x1,y1,x2,y2)
lin=[]   # ([(x,y),...],선폭,레이어)
def P(r,x,y,rot=0): assert r in PARTS and r not in pos,r; pos[r]=(x,y,rot)
def T(s,x,y,sz=1.0,rot=0,la=3): txt.append((s,x,y,sz,{1.0:.2,1.2:.2,1.5:.3,2.0:.4,2.5:.4}[sz],rot,la))   # la 3 탑, 4 바텀
def PL(r,lx,ly,rot=0): P(r,E-ly,Y1-lx,rot-ROT)   # 가로 화면 좌표(mm, 왼쪽 위 원점, 아래 +)로 놓기
def TL(s,lx,ly,sz=1.0,rot=0,la=3): T(s,E-ly,Y1-lx,sz,rot-ROT,la)
def table(names,x1,x2,cy,pitch,la=4,sz=1.0):
    h=len(names)*pitch; box.append((x1,cy-h/2-.2,x2,cy+h/2+.2,la))
    for i,n in enumerate(names): T(n,(x1+x2)/2,cy+h/2-pitch*(i+.5),sz,0,la)
# ---- 주요 부품 (핸드오프 4장에서 출발, 변경은 docs/changes.md)
M=-8.0   # MCU 묶음의 y (보드 중심 -6)
BY=7.4   # 버튼/LED 줄
P('U1',0,M,270)
P('CN1',9.1,26.1,180); P('CN2',-9.1,26.1,180)          # 핸드오프 ±8.3 은 실드 핀 구멍이 겹쳐 ±9.1
P('USB1',-23.2,33.9,180); P('USB2',23.2,33.9,180)   # M3 머리/서포트(지름 6)와 0.1 이상 띄움
HY=7.62-24.13; P('CN10',-31.75,HY,270); P('CN11',31.75,HY,270)   # 1번 줄 y 7.62
P('CN3',E-3.5,18.8,180)
# 버튼은 QWIIC 이 있던 아래 가장자리: 확장보드/만능기판을 꽂아도 누를 수 있다
for r,x,n in(('SW1',11.5,'RESET'),('SW2',18.5,'BOOT'),('SW9',25.5,'USER')): PL(r,x,66.7); TL(n,x,64.2,1.2)
# QWIIC 은 수직형: 헤더에 꽂는 기판(x 30 부터)에 가리지 않게 RJ45 와 헤더 사이. 신호 패드가 MCU 쪽
# CN8 은 P0 페어와 P1 페어 사이(페어 길을 막지 않는 자리)
QX=27.2
for r,y in(('CN8',32.6),('CN9',47.4)):
    PL(r,QX,y,90); TL('QWIIC',27.305,{'CN8':28.445,'CN9':43.053}[r],1.0)   # 탑 이름은 사용자가 옮긴 자리
    for k,n in enumerate(('GND','3V3','SDA','SCL')): TL(n,QX,y+1.45*(1.5-k),1.0,0,4)
    box.append((E-y-3.1,Y1-QX-1.85,E-y+3.1,Y1-QX+1.85,4)); TL('QWIIC',QX,y-4.35,1.0,0,4)
PL('R40',31.5,46.6,180); PL('R41',31.5,48.2,180)
P('X1',0,M-11.3,180)
# MCU 위쪽(가로 화면): 볼이 위쪽에 있는 플래시·EEPROM, CFG·ID 스위치를 두 열로
CA,CB=38.2,51.6
PL('U11',CA,21.2,270); PL('U10',CB,21.2,270); PL('SW8',CA,12.5,90); PL('SW7',CB,12.5,90)
PL('RN2',CA+6.9,12.5,90); PL('RN1',CB+6.9,12.5,90)
for r,x,y in(('R39',CA+6.6,20.4),('C60',CA+6.6,22.0),('R37',CB+5.6,19.6),('R38',CB+5.6,21.2),('C59',CB+5.6,22.8)): PL(r,x,y,180)
TL('CFG',CA,17.1,1.2); TL('ID',CB,17.1,1.2)
# MCU 아래쪽: LED 5개 한 줄 (저항 위, 이름 아래)
for i,(led,r,n) in enumerate((('LED1','R9','PWR'),('LED4','R44','U0'),('LED5','R45','U1'),('LED3','R43','ERR'),('LED2','R42','RUN'))):
    x=47+3.7*(i-2); PL(led,x,51.2,270 if i==0 else 90); PL(r,x,47.5,90 if i==0 else 270); TL(n,x,54.7)
# ---- MCU 둘레
P('C6',-5.05,M+8.1,180); P('C7',-5.05,M+9.7,180); P('L2',-9.2,M+6.5,180)
P('C14',-8.2,M+1.9,270); P('C8',-8.0,M-1.15,180); P('C9',-8.0,M-2.6,180); P('C15',-8.2,M-5.6,270)
for r,x in(('R15',1.2),('R21',2.8),('C26',4.4),('C28',6.0)): P(r,x,M+8.25,90)
P('C27',8.3,M+7.4); P('C25',8.3,M+5.4)
for i,r in enumerate(('C5','C2','C3','C4','C10','C17','C16')): P(r,8.0,M+3.75-1.55*i)
P('C1',8.3,M-7.4)
for r,x in(('C21',-5.3),('C23',-3.7),('C11',-.6),('C12',1.0),('C13',2.6),('C18',4.2),('C19',5.8)): P(r,x,M-7.5,270)
P('C22',-6.9,M-10.2,270); P('C24',-5.3,M-10.2,270); P('C20',5.8,M-10.2,270); P('L1',8.5,M-9.8,180)
P('C29',-3.6,M-11.3,270); P('C30',3.6,M-11.3,90)
# ---- 버튼 옆, LED
for r,y in(('R3',24.98),('R2',26.58),('R1',42.0),('C31',43.6),('R4',45.2),('R46',28.18)): PL(r,33.6,y,180)
RY=BY-4.4
# ---- 이더넷 줄 (RJ45 바로 앞)
for x0,ct,led,st in((9.1,('C42','C43'),(('R11',15.0),('R12',16.7)),(('R14',3.45),('R13',5.15))),
                    (-9.1,('C45','C46'),(('R17',-3.35),('R18',-1.65)),(('R20',-16.7),('R19',-15.0)))):
    P(ct[0],x0-.85,16.0,270); P(ct[1],x0+.85,16.0,270)
    for r,x in led+st: P(r,x,16.0,90)
P('R22',.05,16.0,90); P('R23',1.75,16.0,90)   # P1 TD 페어 길을 비우려고 이 줄 저항은 0.9 위로
P('C41',19.6,27.6,90); P('R10',19.6,23.3,90); P('C44',-19.6,27.6,90); P('R16',-19.6,23.3,90)
# ---- USB 전원 경로 (좌우 같은 모양)
for s,ux,d,cc,f,ci,u,co in((-1,-24.4,'D1',('R24','R25'),'F1','C32','U2','C33'),(1,22.3,'D2',('R26','R27'),'F2','C34','U3','C35')):
    P(d,s*23.2,28.6); P(cc[0],s*27.2,29.2,90); P(cc[1],s*28.55,29.2,90); P(f,s*24.1,23.9)
    P(u,ux,19.6,180); P(ci,ux+2.7,20.9); P(co,ux+3.05,19.1)
# ---- 3.3 V 벅 (왼쪽)
P('U4',-24.1,14.6); P('L3',-19.75,14.9); P('C36',-27.1,14.6,270); P('C37',-24.6,17.0)
P('C38',-23.6,11.1,180); PL('C39',27.8,53.6,90); P('R5',-27.0,11.2,180); P('R6',-27.0,9.6)
# ---- USB-UART (오른쪽)
P('U5',22.4,14.2,90); P('C49',26.0,12.5); P('C47',26.0,14.2); P('C48',18.9,13.6,180); P('C50',18.9,15.3,180)
# ---- 확장 헤더 커패시터(헤더 1·2번 핀 옆), 전압 감지, JTAG 풀업
for s,a in((-1,('C61','C62','C63','C64')),(1,('C65','C66','C67','C68'))):
    for r,y in zip(a,(7.7,6.0,4.2,2.5)): P(r,s*27.4,y,180 if s<0 else 0)
for r,x,ro in(('R7',-21.5,270),('R8',-23.1,270),('C40',-24.7,270)): P(r,x,RY,ro)
for i,r in enumerate(('R28','R29','R30','R31')): PL(r,30.0,14.8-1.6*i,180)
# ---- CAN 4채널 (같은 모양)
for i,x in enumerate((-20.955,-6.985,6.985,20.955)):
    P(f'CN{4+i}',x,-47.5); P(f'U{6+i}',x-2.1,-36.6,180); P(f'SW{3+i}',x+2.7,-36.4); P(f'R{33+i}',x+5.5,-33.4,90)
    P(f'C{51+2*i}',x-2.74,-32.1,); P(f'C{52+2*i}',x-5.6,-38.6,90)
    PL(f'D{3+i}',80.85,E-x+6.605,90)   # TVS: H 단자 옆 채널 사이 빈칸. CANH·CANL 핀이 회로 쪽, GND 핀이 바깥쪽
    T(f'CAN{i+1}',x-2.1,-30.2,1.5); T('120R',x+5.5,-37.9,1.0,N)
    # 단자 표시: 안쪽에 H|L|G 칸, 가장자리 쪽에 전선이 들어가는 방향 화살표
    for n,dx in(('H',-3.5),('L',0),('G',3.5)):
        T(n,x+dx,-42.5,1.2); lin.append(([(x+dx-.7,-50.6),(x+dx+.7,-50.6),(x+dx,-49.6),(x+dx-.7,-50.6),(x+dx,-50.6),(x+dx,-49.9)],.3,3))
    box.append((x-4.85,-43.55,x+4.85,-41.45,3))   # 양끝은 TVS 패드와 0.15 띄움
    for dx in(-1.75,1.75): lin.append(([(x+dx,-43.55),(x+dx,-41.45)],.2,3))
# ---- 실크 (탑: 이름, 바텀: 핀 이름)
TL('EXT-R',63.373,7.33,1.5); TL('EXT-L',63.373,61.087,1.5)   # EXT-L 은 로고 옆, EXT-R 도 같은 x, 커넥터와의 간격도 같게(사용자 지정)
for s,n in((-1,'L'),(1,'R')):
    # 헤더 안쪽에 핀과 같은 줄, 같은 좌우 순서로
    c=s*25.15; box.append((c-4.2,HY-25.5,c+4.2,HY+25.5,4)); T(f'EXT-{n}',s*19.6,HY,1.5,N,4)
    for k in range(40):
        pin=k+1; lab={1:'5V',2:'3V3',3:'GND',4:'GND',39:'GND',40:'GND'}.get(pin) or MCU[f'EXT_{n}{pin-5:02d}'][1:]   # MCU 핀 이름에서 P 를 뺀 것(PF10 -> F10, 사용자 지정)
        T(lab,c+(-2.15 if k%2==0 else 2.15),7.62-2.54*(k//2),1.2,0,4)
table(['GND','GND','TX','RX','TRST','TMS','TCK','TDI','TDO','3V3'],28.788,33.688,18.673,1.45)   # 커넥터 바로 뒤(사용자 지정)
T('JTAG',27.59,18.8,1.2,N);   # 패드와 0.2 (JLC 기준 0.15)
T('JTAG',27.688,18.673,1.2,N,4)
TL('USB',7.239,65.659,1.2,90); TL('DBG',7.493,2.921,1.2,90)   # 여기부터 보드 이름·로고까지 사용자가 맞춘 자리
for n,x,y in(('P0',26.289,22.2),('IN',26.162,24.36),('P1',26.289,38.2),('OUT',27.178,40.6)): TL(n,x,y,1.5)
# 보드 이름과 CAN1~4 는 CAN 변과 나란한 방향(세로로 세웠을 때 바로 읽힘), 로고는 가로 화면에서 바로 읽히게 [사용자 지정]
TL('BARAM-ECAT-H6E',63.754,35.179,2.5,90); TL('R1.0',64.45,12.59,1.5,90)
LOGO=(56.515,58.166,16.0)   # 가로 화면 오른쪽 위 모서리 x, y 와 길이. EasyEDA 이미지는 이 모서리가 기준이고 270° 회전
HI=3.0   # 고정 구멍: 가장자리에서 3 mm (사용자 지정, 기존 보드와 동일)
HOLES=[(sx*(E-HI),y) for y in(Y1-HI,Y1-H+HI) for sx in(-1,1)]; HOLE_D,HOLE_PAD,HOLE_KEEP=3.2,5.4,3.05   # M3: 구멍 3.2, 패드 5.4(외곽과 0.3), 나사머리·서포트 반지름 3

def rotp(x,y,r):
    a=math.radians(r); c,s=round(math.cos(a)),round(math.sin(a)); return x*c-y*s,x*s+y*c
def geom(ref):
    p=PARTS[ref]; x,y,r=pos[ref]; r0=p['rot']; b=p['bb']; mm=.0254
    f=lambda px,py:(lambda q:(x+q[0],y+q[1]))(rotp((px-p['x'])*mm,(py-p['y'])*mm,r-r0))
    c=[f(b[a],b[d]) for a in('minX','maxX') for d in('minY','maxY')]
    bb=(min(q[0] for q in c),min(q[1] for q in c),max(q[0] for q in c),max(q[1] for q in c)); pads=[]
    for q in p['pads']:
        cx,cy=f(q['x'],q['y']); s=q['pad']
        if s[0]=='POLYGON': n=[v for v in s[1] if not isinstance(v,str)]; w,h=(max(n[0::2])-min(n[0::2]))*mm,(max(n[1::2])-min(n[1::2]))*mm; rr=r-r0
        else: w,h=s[1]*mm,s[2]*mm; rr=(q['r'] or 0)+r-r0
        if round(rr/90)%2: w,h=h,w
        pads.append((q['n'],cx,cy,w,h,q['net'],s[0]))
    return bb,pads
def tbb(t):
    s,x,y,sz,lw,r,_=t; w,h=len(s)*sz*.98-.25*sz+lw,sz+lw
    if r%180: w,h=h,w
    return x-w/2,y-h/2,x+w/2,y+h/2
if __name__=='__main__':
    miss=sorted(set(PARTS)-set(pos)); print('배치',len(pos),'/',len(PARTS),'빠짐',miss)
    G={r:geom(r) for r in pos}; bad=0; TOL=.08
    ov=lambda a,b:(min(a[2],b[2])-max(a[0],b[0]),min(a[3],b[3])-max(a[1],b[1]))
    L=list(G)
    for i,a in enumerate(L):
        for b in L[i+1:]:
            o=ov(G[a][0],G[b][0])
            if min(o)>-.145: bad+=1; print('간격 0.15 미만',a,b,[round(v,2) for v in o])
        x1,y1,x2,y2=G[a][0]
        if x1<-E-.15 or x2>E+.15 or y1<Y1-H-.15 or y2>Y1+.15: bad+=1; print('외곽 밖',a,[round(v,2) for v in G[a][0]])
        for hx,hy in HOLES:
            if math.hypot(max(x1-hx,0,hx-x2),max(y1-hy,0,hy-y2))<HOLE_KEEP: bad+=1; print('구멍 간섭',a,(hx,hy))
        for n,cx,cy,w,h,_,_ in G[a][1]:
            if abs(cx)+w/2>E-.3 or cy+h/2>38.7 or cy-h/2<Y1-H+.3: bad+=1; print('패드-외곽 0.3 미만',a,n)
    LH=LOGO[2]*.232561; lb=(E-LOGO[1]-LH,Y1-LOGO[0],E-LOGO[1],Y1-LOGO[0]+LOGO[2])
    for r in L:
        if min(ov(lb,G[r][0]))>-.2: bad+=1; print('로고-부품',r)
    for t in txt:
        if t[6]==3 and min(ov(lb,tbb(t)))>-.2: bad+=1; print('로고-글자',t[0])
    for i,t in enumerate(txt):
        tb=tbb(t)
        if tb[0]<-E+.2 or tb[2]>E-.2: bad+=1; print('글자 외곽',t[0],round(tb[0],2),round(tb[2],2))
        for r in L:
            if t[6]==4:      # 바텀 글자는 관통 패드만 본다
                for q,(n,cx,cy,w,h,_,_) in zip(PARTS[r]['pads'],G[r][1]):
                    if q['layer']==12 and min(ov(tb,(cx-w/2,cy-h/2,cx+w/2,cy+h/2)))>-.1: bad+=1; print('바텀 글자-패드',t[0],r,n)
                continue
            o=ov(tb,G[r][0])
            if min(o)>TOL: bad+=1; print('글자-부품',t[0],r,[round(v,2) for v in o])
        for u in txt[i+1:]:
            if u[6]!=t[6]: continue
            o=ov(tb,tbb(u))
            if min(o)>.02: bad+=1; print('글자-글자',t[0],u[0],[round(v,2) for v in o])
    for bx in box:
        if bx[4]==4: continue
        for r in L:
            o=ov(bx,G[r][0])
            if min(o)>TOL: bad+=1; print('표-부품',bx,r,[round(v,2) for v in o])
    print('문제',bad)
    mil=lambda v:round(v/.0254,4)
    xy=lambda x,y:dict(zip('xy',out(x,y)))
    json.dump(dict(parts={r:dict(**xy(x,y),rot=(ro+ROT)%360) for r,(x,y,ro) in pos.items()},
        texts=[dict(s=t,**xy(x,y),size=mil(sz),lw=mil(lw),rot=(ro+ROT)%360,layer=la) for t,x,y,sz,lw,ro,la in txt],
        boxes=[[*out(c,d),mil(d-b),mil(c-a),la] for a,b,c,d,la in box],lines=[[[v for p in pts for v in out(*p)],mil(lw),la] for pts,lw,la in lin],outline=[mil(H),mil(W),mil(2)],
        holes=[out(x,y) for x,y in HOLES],hole=[mil(HOLE_D),mil(HOLE_PAD)],
        logo=[mil(LOGO[0]),mil(-LOGO[1]),mil(LH),mil(LOGO[2]),270]),open(B+'place.json','w'),ensure_ascii=False)
    lg=json.load(open(R+'/logo.json')); LP=[]
    for path in (lg['src'] if isinstance(lg['src'],list) else [lg['src']]):
        for sub in path.split('M')[1:]:
            n=[float(v) for v in sub.replace('L',' ').replace('Z',' ').split()]; q=[v for x,y in zip(n[0::2],n[1::2]) for v in(round(10*x,3),round(-10*y,3))]; LP.append(q[:2]+['L']+q[2:])   # 10 mil, y 아래쪽 +. 원본이 아래에서 위로 읽는 방향이라 그대로 쓴다
    old=B+'pcb_applied.json'; old=json.load(open(old)) if os.path.exists(old) else {}
    t=open(os.path.dirname(os.path.abspath(__file__))+'/apply.tpl.js').read()
    for k,v in(('/*DATA*/',open(B+'place.json').read()),('/*OLD*/',json.dumps(old)),('/*LOGO*/',json.dumps(dict(w=lg['h'],h=lg['w'],poly=LP))),('/*OUT*/',B[:-1])): t=t.replace(k,v)
    open(B+'pcb_apply.js','w').write(t)
    from PIL import Image,ImageDraw,ImageFont
    S=16; im=Image.new('RGB',(int(W*S)+40,int(H*S)+40),(0,0,0)); d=ImageDraw.Draw(im)
    q=lambda x,y:((x-X0)*S+20,(Y1-y)*S+20)
    d.rounded_rectangle([*q(-E,39),*q(E,Y1-H)],radius=2*S,outline=(160,0,160),width=2)
    ft=ImageFont.load_default(size=13)
    for r in L:
        b,pads=G[r]; d.rectangle([*q(b[0],b[3]),*q(b[2],b[1])],outline=(120,100,0))
        for n,cx,cy,w,h,net,sh in pads:
            c=(200,40,40) if sh!='ELLIPSE' or r=='U1' else (150,150,150)
            (d.ellipse if sh=='ELLIPSE' else d.rectangle)([*q(cx-w/2,cy+h/2),*q(cx+w/2,cy-h/2)],fill=c)
            if n in('1','A1'): d.ellipse([*q(cx-.15,cy+.15),*q(cx+.15,cy-.15)],fill=(255,255,255))
        d.text(q((b[0]+b[2])/2,(b[1]+b[3])/2),r,fill=(0,220,220),anchor='mm',font=ft)
    for t in txt: b=tbb(t); d.rectangle([*q(b[0],b[3]),*q(b[2],b[1])],outline=(255,204,0) if t[6]==3 else (60,130,60)); d.text(q(t[1],t[2]),t[0],fill=(255,204,0) if t[6]==3 else (60,160,60),anchor='mm',font=ft)
    for pts,lw,la in lin: d.line([v for p in pts for v in q(*p)],fill=(255,204,0),width=max(2,int(lw*S)))
    for b in box: d.rectangle([*q(b[0],b[3]),*q(b[2],b[1])],outline=(255,204,0) if b[4]==3 else (60,130,60),width=2)
    for x,y in HOLES: d.ellipse([*q(x-2.7,y+2.7),*q(x+2.7,y-2.7)],outline=(120,120,120),width=17)
    d.rectangle([*q(lb[0],lb[3]),*q(lb[2],lb[1])],outline=(255,204,0),width=3)
    im.rotate(90,expand=True).save(B+'place.png')
