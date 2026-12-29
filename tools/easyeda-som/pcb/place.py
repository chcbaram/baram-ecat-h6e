# -*- coding: utf-8 -*-
"""layout.py 의 배치를 검사하고 적용 스크립트를 만든다. 좌표는 mm (원점 = 보드 중심, +x 오른쪽, +y 위).
사용: python3 pcb/place.py -> 겹침/외곽/구멍/핵심 거리 검사, build/place.json, build/place.png(미리보기), build/pcb_apply.js
이후 build/pcb_apply.js 를 EasyEDA 에서 실행(invoke codeFile). 잠긴(Lock) 부품과 사용자가 옮긴 부품은 옮기지 않는다."""
import json,os,sys,math
sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from layout import *
import layout
def out(x,y): return round((x+EX)/.0254,4),round((y-EY)/.0254,4)   # mm -> EasyEDA mil (원점 왼쪽 위, 아래가 -)
LP=[]; LB=None   # 로고 윤곽(mil)과 자리. 원본은 아래에서 위로 읽는 방향이라 시계 방향으로 90도 돌린다
if LOGO:
    for path in json.load(open(K.H+'/logo.json'))['src']:
        for sub in path.split('M')[1:]:
            v=[float(a) for a in sub.replace('L',' ').replace('Z',' ').split()]; v=[a for x,y in zip(v[0::2],v[1::2]) for a in(round(-10*y,3),round(-10*x,3))]; LP.append(v[:2]+['L']+v[2:])
    LB=(LOGO[0],LOGO[1]-LOGO[2]*.232561,LOGO[0]+LOGO[2],LOGO[1])
if __name__=='__main__':
    import backsilk; w,h,r,_=backsilk.BOX; box.append((-w/2,-h/2,w/2,h/2,4,r))
    miss=sorted(set(PARTS)-set(pos)-{'J3'}); print('배치',len(pos),'/',len(PARTS),'빠짐',miss)
    G={r:geom(r) for r in pos}; Z={r:phys(r,G) for r in pos}; bad=len(miss); L=list(G); TOL=.05
    def E(*a):
        global bad; bad+=1; print(*a)
    for i,a in enumerate(L):
        for b in L[i+1:]:
            o=ov(Z[a],Z[b])
            if min(o)>-.25: E('몸체·패드 간격 0.25 미만',a,b,[round(v,2) for v in o])
            o=ov(G[a][0],G[b][0])   # EasyEDA DRC 의 부품끼리 0.1 은 실크 외곽선까지 본다
            if min(o)>-.098: E('외곽선 간격 0.1 미만',a,b,[round(v,2) for v in o])
        x1,y1,x2,y2=G[a][0]
        if a not in EDGE and (x1<-EX+.2 or x2>EX-.2 or y1<-EY+.2 or y2>EY-.2): E('외곽 밖',a,[round(v,2) for v in G[a][0]])
        for hx,hy in HOLES:
            if math.hypot(max(x1-hx,0,hx-x2),max(y1-hy,0,hy-y2))<HOLE_KEEP: E('구멍 간섭',a,(hx,hy))
        for n,cx,cy,w,h,_,_ in G[a][1]:
            if abs(cx)+w/2>EX-.3 or abs(cy)+h/2>EY-.3: E('패드-외곽 0.3 미만',a,n)
    for k,q in KEEPOUT:
        for r in L:
            if min(ov(q,G[r][0]))>0: E(k+'-부품',r)
    y=-EY+.6
    def busy(b): return any(min(ov(b,G[r][0]))>-.1 for r in L) or any(min(ov(b,tbb(t)))>-.1 for t in txt) or any(min(ov(b,q[:4]))>-.1 for q in box)
    while y<EY-.6:   # 점선(경계 표시): 부품이 없는 곳에만
        for d0 in DASH:
            if not busy((d0-.1,y-.1,d0+.1,y+1.0)): lin.append(([(d0,y),(d0,y+.9)],.2,3))
        y+=1.5
    def solid(x1,y1,x2,y2,cl=.12,least=.5):   # 외곽선: 부품이 있는 곳에서만 끊는다
        n=round(max(abs(x2-x1),abs(y2-y1))/.1); pt=lambda k:(x1+(x2-x1)*k/n,y1+(y2-y1)*k/n); run=None
        for k in range(n+2):
            x,y=pt(min(k,n)); ok=k<=n and not any(min(ov((x-.1,y-.1,x+.1,y+.1),G[r][0]))>-cl for r in L)
            if ok and run is None: run=k
            if not ok and run is not None:
                if (k-1-run)*.1>=least: lin.append(([pt(run),pt(k-1)],.2,3))
                run=None
    for Q in OUTLINES:
        for q in((0,1,2,1),(0,3,2,3),(0,1,0,3),(2,1,2,3)): solid(*(Q[k] for k in q))
    for i,t in enumerate(txt):
        tb=tbb(t)
        for Q in OUTLINES:
            if min(ov(tb,Q))>-.3 and not(tb[0]>Q[0]+.3 and tb[1]>Q[1]+.3 and tb[2]<Q[2]-.3 and tb[3]<Q[3]-.3): E('글자가 외곽선에 걸침',t[0])
        if tb[0]<-EX+.2 or tb[2]>EX-.2 or tb[1]<-EY+.2 or tb[3]>EY-.2: E('글자 외곽',t[0],[round(v,2) for v in tb])
        for r in (L if t[6]==3 else []):
            o=ov(tb,G[r][0])
            if min(o)>TOL: E('글자-부품',t[0],r,[round(v,2) for v in o])
        for u in txt[i+1:]:
            if u[6]==t[6] and min(ov(tb,tbb(u)))>.02: E('글자-글자',t[0],u[0])
        for hx,hy in HOLES:
            if math.hypot(max(tb[0]-hx,0,hx-tb[2]),max(tb[1]-hy,0,hy-tb[3]))<HOLE_KEEP: E('구멍-글자',t[0])
    for k,b in([(r,G[r][0]) for r in L] if LOGO and LOGO[3]==3 else [])+[(t[0],tbb(t)) for t in txt if LOGO and t[6]==LOGO[3]]:
        if LB and min(ov(LB,b))>.02: E('로고 겹침',k)
    for n,x,y,d,net,_h in JPAD:   # 아랫면 패드와 아랫면 글자
        for t in txt:
            if t[6]==4 and min(ov((x-d/2,y-d/2,x+d/2,y+d/2),tbb(t)))>-.15: E('글자-JTAG 패드',t[0],n)
    pd={(r,q[0]):q for r in L for q in G[r][1]}; far=0; n=0
    for it in NEAR.replace('\n',';').split(';'):
        if not it.strip(): continue
        a,b,m=it.split(); a,b=(pd[tuple(x.split('.'))] for x in(a,b)); d=math.hypot(a[1]-b[1],a[2]-b[2]); n+=1
        if a[5]!=b[5]: E('넷이 다름',it,a[5],b[5])
        if d>float(m): far+=1; print('멀다',it.strip(),'->',round(d,2))
    for f in CHECKS:
        for x in f(G): E('보드 전용',f.__name__,*x)
    bad+=backsilk.check(); backsilk.preview(B+'back.png')
    print('핵심 거리',n,'개, 기준 초과',far); print('문제',bad)
    mil=lambda v:round(v/.0254,4); xy=lambda x,y:dict(zip('xy',out(x,y)))
    json.dump(dict(parts={**{r:dict(**xy(x,y),rot=ro%360) for r,(x,y,ro) in pos.items()},'J3':dict(**xy(JX,JY),rot=180,layer=2)},   # J3: 아랫면 JTAG 패드. EasyEDA 는 아랫면 부품을 위아래로 뒤집어 놓으므로 180도 돌린다
       
        texts=[dict(s=t,**xy(x,y),size=mil(sz),lw=mil(lw),rot=ro%360,layer=la) for t,x,y,sz,lw,ro,la in txt],
        boxes=[[*out(a,d),mil(c-a),mil(d-b),la,*map(mil,r)] for a,b,c,d,la,*r in box],lines=[[[v for p in pts for v in out(*p)],mil(lw),la] for pts,lw,la in lin],
        outline=[mil(W),mil(H),mil(K.CORNER)],holes=[out(x,y) for x,y in HOLES],hole=[mil(HOLE_D),mil(HOLE_PAD)],
        jpads=[],
        logo=[*out(LOGO[0]+(LOGO[2] if LOGO[3]==4 else 0),LOGO[1]),mil(LOGO[2]),mil(LB[3]-LB[1]),0,LOGO[3]] if LOGO else None,images=backsilk.images(out,mil)),open(B+'place.json','w'),ensure_ascii=False)
    old=B+'pcb_applied.json'; old=json.load(open(old)) if os.path.exists(old) else {}
    t=K.render(open(os.path.dirname(os.path.abspath(__file__))+'/apply.tpl.js',encoding='utf-8').read())
    for k,v in(('/*DATA*/',open(B+'place.json').read()),('/*OLD*/',json.dumps(old)),('/*LOGO*/',json.dumps(LP)),('/*OUT*/',B[:-1])): t=t.replace(k,v)
    open(B+'pcb_apply.js','w').write(t)
    from PIL import Image,ImageDraw,ImageFont,ImageChops
    Z=24; im=Image.new('RGB',(int((W+4)*Z)+40,int(H*Z)+40),(0,0,0)); d=ImageDraw.Draw(im); q=lambda x,y:((x+EX+1)*Z+20,(EY-y)*Z+20)
    r4=lambda b:[*q(b[0],b[3]),*q(b[2],b[1])]
    d.rounded_rectangle(r4((-EX,-EY,EX,EY)),radius=K.CORNER*Z,outline=(160,0,160),width=2); ft=ImageFont.load_default(size=13)
    for Q in OUTLINES: d.rectangle(r4(Q),outline=(60,60,160))
    for _,q0 in KEEPOUT: d.rectangle(r4(q0),fill=(35,35,60))
    for r in L:
        b,pads=G[r]; d.rectangle(r4(b),outline=(120,100,0))
        for n,cx,cy,w,h,net,sh in pads:
            (d.ellipse if sh=='ELLIPSE' else d.rectangle)(r4((cx-w/2,cy-h/2,cx+w/2,cy+h/2)),fill=(60,110,60) if net=='GND' else (200,40,40))
            if n in('1','A1B12'): d.ellipse(r4((cx-.12,cy-.12,cx+.12,cy+.12)),fill=(255,255,255))
        d.text(q((b[0]+b[2])/2,(b[1]+b[3])/2),r,fill=(0,220,220),anchor='mm',font=ft)
    for t in txt: d.rectangle(r4(tbb(t)),outline=(90,80,0)); d.text(q(t[1],t[2]),t[0],fill=(255,204,0),anchor='mm',font=ImageFont.load_default(size=int(t[3]*Z*.9)))
    for pts,lw,la in lin: d.line([v for p in pts for v in q(*p)],fill=(255,204,0),width=max(2,int(lw*Z)))
    for b in box: d.rectangle(r4(b),outline=(255,204,0),width=2)
    for x,y in HOLES: d.ellipse(r4((x-HOLE_PAD/2,y-HOLE_PAD/2,x+HOLE_PAD/2,y+HOLE_PAD/2)),outline=(120,120,120),width=int((HOLE_PAD-HOLE_D)/2*Z))
    if LOGO:
        m=Image.new('1',im.size); xs=[v for a in LP for v in(a[0],*a[3::2])]; ys=[v for a in LP for v in(a[1],*a[4::2])]; k=LOGO[2]/(max(xs)-min(xs))
        for a in LP:
            c=[a[0],a[1],*a[3:]]; o=Image.new('1',im.size); ImageDraw.Draw(o).polygon([q(LOGO[0]+(x-min(xs))*k,LOGO[1]-(max(ys)-y)*k) for x,y in zip(c[0::2],c[1::2])],fill=1); m=ImageChops.logical_xor(m,o)
        im.paste((255,204,0),(0,0),m); d.rectangle(r4(LB),outline=(90,80,0))
    for n,x,y,dd,net,_h in JPAD: d.ellipse(r4((x-dd/2,y-dd/2,x+dd/2,y+dd/2)),outline=(90,160,255),width=2)
    im.save(B+'place.png')
