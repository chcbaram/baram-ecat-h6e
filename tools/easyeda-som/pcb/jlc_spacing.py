"""place.py 의 배치를 JLCPCB 기준과 대조한다: python3 pcb/jlc_spacing.py
부품 몸체 사이: https://jlcpcb.com/help/article/minimum-spacing-for-smd-components (표에 없는 커넥터·버튼 등은 빼고 패드 간격만 본다)
패드 사이(다른 넷) 0.15, 패드-보드 끝 0.2(깎아 내는 외곽): https://jlcpcb.com/capabilities/pcb-capabilities"""
import sys,io,contextlib,math,os,re
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=[H,H+'/pcb']; f=H+'/pcb/place.py'; g={'__name__':'x','__file__':f}
with contextlib.redirect_stdout(io.StringIO()): exec(compile(open(f).read(),f,'exec'),g)
C={'0402':(1.0,.5),'0603':(1.6,.8),'0805':(2.0,1.25),'1206':(3.2,1.6)}
def info(r):
    fp=g['PARTS'][r]['fp']; m=re.fullmatch(r'\D*?(0402|0603|0805|1206)\D*',fp)
    if m: k,(l,w)='chip',C[m[1]]; n=int(m[1])
    else:
        q=re.search(r'_L([\d.]+)-W([\d.]+)',fp)
        if not q: return None
        a,b=float(q[1]),float(q[2]); n=0
        k='QFN' if re.search('QFN|VSON|WSON',fp) else 'QFP' if 'QFP' in fp else 'SOP' if 'SOP' in fp else 'SOT' if 'SOT' in fp else 'other'
        l,w=a,b
    P=g['geom'](r)[1]; cx=(min(p[1]-p[3]/2 for p in P)+max(p[1]+p[3]/2 for p in P))/2; cy=(min(p[2]-p[4]/2 for p in P)+max(p[2]+p[4]/2 for p in P))/2
    if (g['pos'][r][2]/90)%2: l,w=w,l
    return k,n,(cx-l/2,cy-w/2,cx+l/2,cy+w/2)
I={r:info(r) for r in g['pos']}; print('몸체 크기 모름',[r for r in I if not I[r]])
def lim(a,b):
    ks={a[0],b[0]}
    if 'QFN' in ks: return 1.0 if ks!={'QFN','other'} else None
    if 'QFP' in ks: return 1.0 if 'SOT' in ks else 1.25 if 'SOP' in ks else .5 if 'chip' in ks else None
    if ks=={'chip'}: m=max(a[1],b[1]); return .35 if min(a[1],b[1])==1206 else {402:.15,603:.18,805:.18,1206:.25}[m]
    if 'SOP' in ks: return .4 if len(ks)>1 and 'other' not in ks else .5 if ks=={'SOP'} else None
    if 'SOT' in ks: return .4 if ks=={'SOT'} else .2 if 'chip' in ks else None
R=[r for r in I if I[r]]; bad=[]; lo=[]
for i,a in enumerate(R):
    for b in R[i+1:]:
        p,q=I[a][2],I[b][2]; d=math.hypot(max(p[0]-q[2],q[0]-p[2],0),max(p[1]-q[3],q[1]-p[3],0)); m=lim(I[a],I[b])
        if m and d<m-.005: bad.append((round(d,2),m,a,b,g['PARTS'][a]['fp'][:12],g['PARTS'][b]['fp'][:12]))
print('몸체 간격이 JLCPCB 표보다 작은 것',len(bad)); [print('  ',*x) for x in sorted(bad)]

G={r:g['geom'](r)[1] for r in g['pos']}; L=list(G); box=lambda p:(p[1]-p[3]/2,p[2]-p[4]/2,p[1]+p[3]/2,p[2]+p[4]/2); near=[]
D=lambda a,b:math.hypot(max(a[0]-b[2],b[0]-a[2],0),max(a[1]-b[3],b[1]-a[3],0))
for i,a in enumerate(L):
    for b in L[i+1:]:
        for p in G[a]:
            for q in G[b]:
                if p[5]!=q[5]: near.append((round(D(box(p),box(q)),3),a+'.'+p[0],b+'.'+q[0]))
near.sort(); print('다른 넷 패드 간격 최소',near[:3],'기준 미만',sum(n[0]<.15 for n in near))
e=sorted((round(min(g['EX']-abs(p[1])-p[3]/2,g['EY']-abs(p[2])-p[4]/2),2),r+'.'+p[0]) for r in L for p in G[r]); print('패드-보드 끝 최소',e[:2],'기준 미만',sum(x[0]<.2 for x in e))
