"""실제로 부어진 동박(build/poured.json) 검사: 전원·GND 비아가 자기 면에 정말 닿는지, 면이 몇 조각인지. 층 그림도 만든다. python3 route/poured.py [그림 폴더]"""
import sys,os,json,math,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import rt
from rt import W2,H2
D=json.load(open(rt.B+'poured.json')); R=json.load(open(rt.B+'routes_board.json')); PP={p[0]:p for p in D['pp']}
TX=lambda v:rt.X(v*10); TY=lambda v:rt.Y(v*10)   # 부어진 면은 10 mil 단위로 나온다
def rings(src):
    if src and isinstance(src[0],list): return [r for s in src for r in rings(s)]
    if src and src[0]=='CIRCLE': cx,cy,r=src[1:4]; return [[(TX(cx+r*math.cos(a*math.pi/12)),TY(cy+r*math.sin(a*math.pi/12))) for a in range(24)]]
    out=[]; i=0; cur=[]; mode='L'
    while i<len(src):
        t=src[i]
        if isinstance(t,str):
            if t in('ARC','CARC'):   # 각도, 끝점 -> 짧은 직선으로
                a=math.radians(src[i+1]); x1,y1=src[i+2],src[i+3]; x0,y0=raw; dx,dy=x1-x0,y1-y0; L=math.hypot(dx,dy)
                if L>1e-6 and abs(a)>1e-3:
                    r=L/2/math.sin(a/2); h=r*math.cos(a/2); cx,cy=(x0+x1)/2-dy/L*h,(y0+y1)/2+dx/L*h; b=math.atan2(y0-cy,x0-cx); n=max(2,int(abs(a)/.3))
                    for k in range(1,n): cur.append((TX(cx+abs(r)*math.cos(b+a*k/n)),TY(cy+abs(r)*math.sin(b+a*k/n))))
                cur.append((TX(x1),TY(y1))); raw=(x1,y1); i+=4; continue
            i+=1; continue
        raw=(src[i],src[i+1]); cur.append((TX(raw[0]),TY(raw[1]))); i+=2
    return [cur] if len(cur)>2 else []
def inP(x,y,A):
    r=False
    for i in range(len(A)):
        (a,b),(c,d)=A[i-1],A[i]
        if (b>y)!=(d>y) and x<(c-a)*(y-b)/(d-b)+a: r=not r
    return r
F=collections.defaultdict(list)
for o in D['out']:
    p=PP[o['pour']]
    for f in o['fills']:
        rg=rings(f['path']); 
        if rg and f.get('fill',True): F[p[1]].append(rg)
def area(A): return abs(sum(A[i-1][0]*A[i][1]-A[i][0]*A[i-1][1] for i in range(len(A))))/2
def hit(name,x,y,r):   # 비아 둘레에서 면에 닿는 비율
    pts=[(x+(r+.02)*math.cos(k*math.pi/8),y+(r+.02)*math.sin(k*math.pi/8)) for k in range(16)]
    best=(0,-1)
    for i,rg in enumerate(F[name]):
        n=sum(1 for q in pts if sum(inP(*q,A) for A in rg)%2); best=max(best,(n,i))
    return best
def partial(vias,names):   # 전원 비아인데 자기 L3 영역의 가장자리에 걸쳐 덜 닿는 것(둘레 16칸 중 1~11칸)
    return [(v[0],round(v[1],2),round(v[2],2),n) for v in vias if 'L3_'+v[0] in names for n in [hit('L3_'+v[0],v[1],v[2],v[4]/2)[0]] if 0<n<12]
if __name__=='__main__':
    q=partial(R['vias'],F); print('L3 영역에 걸치기만 한 비아',len(q)); [print('  ',*t) for t in q]
    for n,L in F.items(): a=sorted((round(area(r[0]),1) for r in L),reverse=True); print(n,'조각',len([v for v in a if v>.5]),a[:6])
    bad=0
    for v in R['vias']:
        for name in ({2:['GND_BOT'],4:['GND_IN1'],6:['GND_IN1','GND_IN4']}[rt.K.NL] if v[0]=='GND' else ['L3_'+v[0]] if 'L3_'+v[0] in F else []):
            n,i=hit(name,v[1],v[2],v[4]/2)
            if n<4:
                bad+=1
                if bad<30: print('면에 안 닿음',v,name,n)
    print('닿지 않는 비아',bad)
    # GND 조각이 비아나 패드 다리(서멀)로 이어졌는지. 실제 동박은 면 외곽에 폭 0.2 획이 더해져 0.1 넓다
    def near(rg,x,y):
        if sum(inP(x,y,A) for A in rg)%2: return 0
        b=9
        for A in rg:
            for i in range(len(A)):
                (x1,y1),(x2,y2)=A[i-1],A[i]; L=(x2-x1)**2+(y2-y1)**2; t=0 if L==0 else max(0,min(1,((x-x1)*(x2-x1)+(y-y1)*(y2-y1))/L)); b=min(b,math.hypot(x-x1-t*(x2-x1),y-y1-t*(y2-y1)))
        return b
    for name,l in (('GND_TOP',1),('GND_BOT',2),('GND_IN2',16),('GND_IN3',17))[:rt.K.NL//2+1]:
        sp=[]
        for o in D['out']:
            if PP[o['pour']][1]!=name: continue
            for f in o['fills']:
                if not f.get('fill',True): v=[q for q in f['path'] if not isinstance(q,str)]; a=(TX(v[0]),TY(v[1])); b=(TX(v[-2]),TY(v[-1])); sp.append([(a[0]+(b[0]-a[0])*k/20,a[1]+(b[1]-a[1])*k/20) for k in range(21)])
        gv=[(v[1],v[2],v[4]/2) for v in R['vias'] if v[0]=='GND']; n=0
        gt=[([(s[2]+(s[4]-s[2])*k/20,s[3]+(s[5]-s[3])*k/20) for k in range(21)],s[6]/2) for s in R['segs'] if s[0]=='GND' and s[1]==l]
        for rg in F[name]:
            if any(near(rg,x,y)<r+.1 for x,y,r in gv): continue
            k=sum(any(near(rg,x,y)<.22 for x,y in q) for q in sp)+sum(any(near(rg,x,y)<w+.1 for x,y in q) for q,w in gt); xs=[q[0] for q in rg[0]]; ys=[q[1] for q in rg[0]]
            n+=1
            if not k: print(name,'떠 있는 조각',round(area(rg[0]),2),'mm2',[round(q,2) for q in (min(xs),min(ys),max(xs),max(ys))])
        print(name,'조각',len(F[name]),'패드 다리',len(sp),'비아 없이 패드·선으로만 이어진 조각',n)
    if len(sys.argv)>1:
        from PIL import Image,ImageDraw
        k=24
        for l,names in ((1,['GND_TOP']),(2,['GND_BOT']),(15,['GND_IN1']),(16,[n for n in F if n.startswith('L3_') or n=='GND_IN2']),(17,['GND_IN3']),(18,['GND_IN4'])):
            if l not in rt.K.CU: continue
            im=Image.new('RGB',(int(2*W2*k),int(2*H2*k)),(10,12,16)); f=lambda x,y:((x+W2)*k,(H2-y)*k)
            for q,n in enumerate(names):
                m=Image.new('1',im.size)
                from PIL import ImageChops
                for rg in F[n]:
                    o=Image.new('1',im.size)
                    for A in rg: t=Image.new('1',im.size); ImageDraw.Draw(t).polygon([f(*p) for p in A],fill=1); o=ImageChops.logical_xor(o,t)
                    m=ImageChops.logical_or(m,o)
                im.paste((40,110,60) if 'GND' in n else [(190,120,30),(200,70,60),(70,120,200),(120,90,200),(60,170,170),(200,150,60),(110,140,60),(190,90,150),(90,160,220)][q%9],(0,0),m)
            d=ImageDraw.Draw(im)
            for s in R['segs']:
                if s[1]==l: w=max(1,int(s[6]*k)); d.line([f(s[2],s[3]),f(s[4],s[5])],fill=(225,60,45) if l==1 else (70,120,255),width=w)
            for p in rt.load():
                if l in p.L and l in(1,2): d.rounded_rectangle([*f(p.x-p.hw,p.y+p.hh),*f(p.x+p.hw,p.y-p.hh)],radius=0 if p.kind=='rect' else min(p.hw,p.hh)*k,fill=(150,150,80) if p.net!='GND' else (70,150,90))
            for v in R['vias']: x,y=f(v[1],v[2]); r=v[4]/2*k; d.ellipse((x-r,y-r,x+r,y+r),fill=(170,170,170)); r=v[3]/2*k; d.ellipse((x-r,y-r,x+r,y+r),fill=(0,0,0))
            im.save(f'{sys.argv[1]}/pour_{l}.png')
