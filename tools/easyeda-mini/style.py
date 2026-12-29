# -*- coding: utf-8 -*-
"""회로도 모양 검사. run.py 가 부른다(결과는 STYLE 로 시작). 규칙은 rules/schematic.md.
1) 전원 심볼은 레일 끝 세로 부품(커패시터·저항) 바로 위  2) 한 블록 안의 GND 심볼은 같은 높이
3) 글자(넷 이름도)가 글자·포트·부품·선과 겹치지 않게  4) 같은 줄로 보이는데 조금 어긋난 부품
5) 곧게 펼 수 있는 꺾임  6) 나란한 두 선의 꺾임 위치"""
def bb_text(t): x,y,s,z=t; return x,y-z*.2,x+sum(z*(1 if ord(c)>0x1100 else .52) for c in s),y+z*.9
def bb_port(p): n,x,y,sd=p; w=45+5*len(n); return (x-w,y-4.5,x,y+4.5) if sd=='L' else (x,y-4.5,x+w,y+4.5)   # 포트 높이와 핀 간격이 같은 10
def bb_comp(c):
    v=list(c.pins.values()); xs=[q[0] for q in v]; ys=[q[1] for q in v]; m=0 if len(v)>2 else 6; return min(xs)+(10 if m==0 else -m),min(ys)+(0 if m==0 else -m),max(xs)-(10 if m==0 else -m),max(ys)-(0 if m==0 else -m)
def bb_lab(l): n,x,y,r=l[:4]; w=6.95*sum({'M':.83,'W':.94,'I':.28}.get(c,.69 if c.isupper() else .556) for c in n); return (x-7,y,x-.6,y+w) if r else (x,y+.6,x+w,y+7)   # 넷 이름은 선 바로 위
hit=lambda a,b,m=0:min(a[2],b[2])-max(a[0],b[0])>m and min(a[3],b[3])-max(a[1],b[1])>m
def bb_pin(c):
    """2핀 부품을 핀 끝까지만 본 크기. 넷 이름은 핀 바로 앞까지 와도 된다"""
    if len(c.pins)>2: return bb_comp(c)
    (a,b,*_),(p,q,*_)=c.pins.values(); return (min(a,p)-6*(a==p),min(b,q)-6*(b==q),max(a,p)+6*(a==p),max(b,q)+6*(b==q))
hor=lambda s:s[0][1]==s[1][1]
on=lambda p,s:min(s[0][0],s[1][0])<=p[0]<=max(s[0][0],s[1][0]) and min(s[0][1],s[1][1])<=p[1]<=max(s[0][1],s[1][1])
bb_seg=lambda s,m=.5:(min(s[0][0],s[1][0])-m,min(s[0][1],s[1][1])-m,max(s[0][0],s[1][0])+m,max(s[0][1],s[1][1])+m)
def bends(pg):
    """5) 핀이나 줄기까지 곧게 갈 수 있는데 ㄹ 모양으로 꺾인 선  6) 나란히 가다 서로 멀어지는 두 선이 조금 다른 자리에서 꺾임"""
    S=list({tuple(sorted((a,b))) for P,_ in pg.w for a,b in zip(P,P[1:])}); fix={v[:2] for c in pg.c for v in c.pins.values()}|{f[2:4] for f in pg.f}|{p[1:3] for p in pg.p}
    far=lambda s,p:s[1] if s[0]==p else s[0]
    for p in sorted({q for s in S for q in s}-fix):                       # 일직선으로 이어진 토막은 하나로
        k=[s for s in S if on(p,s)]
        if len(k)==2 and all(p in s for s in k) and hor(k[0])==hor(k[1]): S=[s for s in S if s not in k]+[tuple(sorted((far(k[0],p),far(k[1],p))))]
    S.sort(); at=lambda p:[s for s in S if on(p,s)]; free=lambda p:p not in fix and len(at(p))==2 and all(p in s for s in at(p))
    def clear(new,old,ok=()):
        """새 토막이 다른 선의 끝·핀·부품·글자에 닿지 않는가. 엇갈리는 것은 괜찮다"""
        R=[s for s in S if s not in old]; ends={q for s in new for q in s}
        for s in new:
            if s[0]==s[1]: continue
            if any(on(q,s) and q not in ok for q in fix|{q for r in R for q in r}) or any(on(q,r) and q not in ok for q in s for r in R): return False
            if any(hit(bb_seg(s),bb_comp(c)) for c in pg.c if not any(on(v[:2],s) for v in c.pins.values())): return False
            if any(hit(bb_seg(s),bb_text(t)) for t in pg.t) or any(hit(bb_seg(s),bb_port(p)) for p in pg.p if not on(p[1:3],s)): return False
        return True
    Z=[]; o=[]
    for s in S:
        a,b=s
        if not(free(a) and free(b)): continue
        u,v=(next(t for t in at(p) if t!=s) for p in s); i=0 if hor(u) else 1
        if hor(u)==hor(s) or hor(v)==hor(s): continue
        fa,fb=far(u,a),far(v,b)
        if (fa[i]-a[i])*(fb[i]-b[i])<0: Z.append((s,u,v,fa,fb,i))
    used=set()                                                            # 계단 하나를 두 번 알리지 않는다
    for s,u,v,fa,fb,i in sorted(Z,key=lambda z:sum(abs(z[0][0][k]-z[0][1][k]) for k in(0,1))):
        if s in used: continue
        for p,q,fp,fq in((s[0],s[1],fa,fb),(s[1],s[0],fb,fa)):            # fq 쪽 모서리를 p 의 높이로 옮겨 본다
            c=(fq[0],p[1]) if i==0 else (p[0],fq[1]); w=[t for t in at(fq) if t not in(u,v)]
            if free(fq) and hor(w[0])==hor(s): g=far(w[0],fq); good=clear([(fp,c),(c,g)],[s,u,v,w[0]],(fp,g))
            elif fq not in fix and w and all(hor(t)==hor(s) for t in w) and any(on(c,t) for t in w): good=clear([(fp,c)],[s,u,v],(fp,c))
            else: continue
            if good: o.append((pg.name,'곧게 펼 수 있는 꺾임',s[0],s[1],'모서리를',c)); used|={s,u,v}; break
    for n,(s,u,v,fa,fb,i) in enumerate(Z):
        for t,x,y,ga,gb,k in Z[n+1:]:
            d=abs(s[0][i]-t[0][i]); j=1-i
            if k!=i or not 0<d<=30 or min(s[1][j],t[1][j])>=max(s[0][j],t[0][j]): continue
            for (p,r),(q,z) in(((s[0],u),(t[1],y)),((s[1],v),(t[0],x))):  # 가까운 쪽 두 선이 나란한가
                if abs(p[j]-q[j])<=20 and min(r[1][i],z[1][i])>max(r[0][i],z[0][i]):
                    mv=lambda e,to:tuple(to if m==i else e[m] for m in(0,1))
                    if any(clear([(f1,mv(e[0],to)),(mv(e[0],to),mv(e[1],to)),(mv(e[1],to),f2)],[e,e1,e2],(f1,f2)) for e,e1,e2,f1,f2,to in((s,u,v,fa,fb,t[0][i]),(t,x,y,ga,gb,s[0][i]))): o.append((pg.name,'나란한 두 선의 꺾임 위치가 다름',s,t)); break
    return o
def check(pages):
    o=[]
    for pg in pages:
        o+=bends(pg)
        S=[(a,b) for P,_ in pg.w for a,b in zip(P,P[1:])]; two={v[:2]:c for c in pg.c if len(c.pins)==2 for v in c.pins.values()}; allp={v[:2] for c in pg.c for v in c.pins.values()}
        vert=lambda c:len({v[0] for v in c.pins.values()})==1
        for t,net,x,y,r in pg.f:
            if t!='Power' or r: continue
            q=(x,y); e=[b if a==q else a for a,b in S if q in(a,b)]; seen={q}
            while e and e[0][0]==x and q not in allp:
                q=e[0]; seen.add(q); e=[b if a==q else a for a,b in S if q in(a,b) and (b if a==q else a) not in seen]
                e.sort(key=lambda z:z[0]!=x)
            if q in allp or not e: continue      # 바로 아래가 핀이면 좋다
            todo=[q]; got={q}; ends=[]           # 옆으로 꺾였다면 그 레일에 세로 부품이 있는지 본다
            while todo:
                z=todo.pop()
                if z in two and vert(two[z]) and max(v[1] for v in two[z].pins.values())==z[1]: ends.append((two[z].ref,z[0]))
                for a,b in S:
                    for u,v in((a,b),(b,a)):
                        if u==z and v not in got and v[1]==z[1]: got.add(v); todo.append(v)
            if ends: o.append((pg.name,'전원 심볼이 부품과 열이 다름',net,(x,y),'맞출 곳',ends[:3]))
        G=[(x,y) for t,n,x,y,r in pg.f if t=='Ground' and not r]
        for i,(x,y) in enumerate(G):
            for x2,y2 in G[i+1:]:
                if abs(x-x2)<=160 and 0<abs(y-y2)<45: o.append((pg.name,'GND 높이가 다름',(x,y),(x2,y2)))
        for i,t in enumerate(pg.t):
            b=bb_text(t)
            for u in pg.t[i+1:]:
                if hit(b,bb_text(u)): o.append((pg.name,'글자-글자 겹침',t[2],u[2]))
            for p in pg.p:
                if hit(b,bb_port(p),1): o.append((pg.name,'글자-포트 겹침',t[2],p[0]))
            for c in pg.c:
                if hit(b,bb_comp(c),1): o.append((pg.name,'글자-부품 겹침',t[2],c.ref))
            for a,e in S:
                if hit(b,(min(a[0],e[0])-.5,min(a[1],e[1])-.5,max(a[0],e[0])+.5,max(a[1],e[1])+.5)): o.append((pg.name,'글자-선 겹침',t[2],a,e)); break
        for l in pg.l:
            b=bb_lab(l); w=[(l[0],s) for s in S if hit(b,bb_seg(s))]+[(l[0],p[0]) for p in pg.p if hit(b,bb_port(p),1)]+[(l[0],t[2]) for t in pg.t if hit(b,bb_text(t))]+[(l[0],c.ref) for c in pg.c if hit(b,bb_pin(c))]+[(l[0],m[0]) for m in pg.l if m is not l and hit(b,bb_lab(m))]
            if w: o.append((pg.name,'넷 이름 겹침. at= 으로 옮긴다',l[1:3],*w[:2]))
        for i,p in enumerate(pg.p):
            for u in pg.p[i+1:]:
                if hit(bb_port(p),bb_port(u)): o.append((pg.name,'포트-포트 겹침',p[0],u[0],p[1:3]))
        C=[c for c in pg.c if len(c.pins)==2 and vert(c)]
        for i,c in enumerate(C):
            for d in C[i+1:]:
                p,q=([v[1] for v in z.pins.values()] for z in(c,d)); e=abs(max(p)-max(q)),abs(sum(p)-sum(q))/2   # 위쪽 핀이나 가운데 중 하나는 맞아야 한다(심볼 길이는 부품마다 다르다)
                if 0<min(e)<10 and abs(c.x-d.x)<200: o.append((pg.name,'부품 줄이 조금 어긋남',c.ref,d.ref,e))
    return o
