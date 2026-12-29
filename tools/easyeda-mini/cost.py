"""발주 비용을 늘리는 것을 미리 찾는다(JLCPCB). 회로도를 그린 뒤, 배선 전, 배선 뒤, 발주 전에 돌린다.
  python3 cost.py [장 수=5]         부품을 조회해 build/cost_parts.json 에 적어 두고 점검
  python3 cost.py [장 수] --cached  적어 둔 조회 결과로만
'추가'가 하나라도 있으면 그대로 진행하지 말고 사용자에게 먼저 묻는다. 사용자가 받아들인 것은 board.json 의 "cost_ok" 에 낱말로 적는다(예: ["LFE5U"]). 금액은 공개된 요금표로 낸 어림값이고 실제 값은 견적 화면이 맞다."""
import sys,os,re,json,io,contextlib,importlib.util as IU,collections,math
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/pages']
import board as K
# 2026-12-27 에 확인: jlcpcb.com/help/article/pcb-assembly-price, /capabilities/pcb-capabilities, /capabilities/pcb-assembly-capabilities
ECO=dict(setup=8.18,stencil=1.53,feeder=3.07); STD=dict(setup=25.56,stencil=8.21,feeder=1.53); HAND,JOINT,CONFIRM=3.58,.0164,.45
FIX=[(29,16.42),(99,24.63),(199,41.04),(349,82.09),(499,123.13),(10**9,164.18)]; XRAY=[(10,1.64),(50,.82),(200,.49),(500,.33),(1000,.25),(3000,.16),(10**9,.082)]
tier=lambda T,n:next(p for m,p in T if n<=m); load=lambda f:json.load(open(K.B+f)) if os.path.exists(K.B+f) else None
def parts():   # {번호: C코드}: 회로도에서 읽는다. 조립하지 않는 부품은 뺀다
    with contextlib.redirect_stdout(io.StringIO()):
        import sch
        for m in K.PAGES:   # 파일 경로로 읽는다: 페이지 이름이 IO 면 파이썬의 io 와 겹친다
            f=f'{H}/pages/{m.lower()}.py'
            if os.path.exists(f): q=IU.spec_from_file_location('page_'+m.lower(),f); q.loader.exec_module(IU.module_from_spec(q))
    miss=[m for m in K.PAGES if os.path.exists(f'{H}/pages/{m.lower()}.py') and not any(p.name==m and p.c for p in sch.Page.all)]
    if miss: raise SystemExit(f'부품을 읽지 못한 회로도 페이지: {miss}')
    return {c.ref:str(c.lcsc) for p in sch.Page.all for c in p.c if not getattr(c,'nobom',False)}
def lookup(codes,cached):
    C=load('cost_parts.json') or {}; ok=codes   # ok: 이번에 조회된 것. 조회가 실패하면 옛 값으로 대신하지 않는다
    if not cached:
        import jlc; from concurrent.futures import ThreadPoolExecutor
        def one(c):
            for _ in range(3):
                try:
                    x=next((x for x in jlc.q(c,5) if x.get('componentCode')==c),None)
                    return c,x and dict(model=x['componentModelEn'],fp=x['componentSpecificationEn'],lib='Basic' if x['componentLibraryType']=='base' else 'Preferred' if x.get('preferredComponentFlag') else 'Extended',std=x.get('componentProductType')==2,stock=x['stockCount'],price=(x.get('componentPrices') or [{}])[0].get('productPrice') or 0)
                except Exception: pass
            return c,None
        with ThreadPoolExecutor(4) as ex: N={c:v for c,v in ex.map(one,sorted(codes)) if v}
        C.update(N); ok=N
        json.dump(C,open(K.B+'cost_parts.json','w'),ensure_ascii=False,indent=0,sort_keys=True)
    return {c:C.get(c) if c in ok else None for c in codes}
def pcb(std):   # 기판: [(구분, 무엇, 고치는 법)]
    o=[]; t=open(H+'/pcb/rules.js',encoding='utf-8').read(); m=re.search(r'viaOuterdiameterMin:([\d.]+)',t)
    if m and float(m[1])<.45: o.append(('추가',f'PCB 규칙이 지름 {m[1]} 비아를 허용한다','pcb/rules.js 의 viaOuterdiameterMin 을 0.45 로'))
    R=load('routes_board.json') or load('routes.json'); n=0
    if R:
        c=collections.Counter((round(v[3],2),round(v[4],2)) for v in R['vias']); n=len(R['vias'])
        for (h,d),k in sorted(c.items()):
            if h<.195 or h<.295 and d<.445: o.append(('추가',f'비아 {h}/{d} mm {k}개','구멍 0.2 이상, 지름 0.45 이상으로. 0.8 mm BGA 도 0.45 로 된다'))
    if K.NL>6: o.append(('추가',f'{K.NL}층','6층 이하로'))
    if max(K.W,K.HT)>100: o.append(('확인',f'보드 {K.W:g} x {K.HT:g} mm: 한 변이 100 을 넘는다','견적에서 100 이하일 때와 비교'))
    P=load('pcb_parts.json') or []; P=P if isinstance(P,list) else list(P.values()); n+=sum(p.get('layer')==12 for c in P for p in c['pads'])
    if n/(K.W*K.HT)*1e6>1e5: o.append(('확인',f'구멍 밀도 {n/(K.W*K.HT)*100:.1f} 만 개/m2','10만을 넘으면 조금 붙을 수 있다. 견적에서 본다'))
    if std:
        if min(K.W,K.HT)<70: o.append(('확인',f'보드 {K.W:g} x {K.HT:g} mm: Standard 조립의 최소 70 x 70 보다 작다','주문할 때 패널이나 레일을 더한다. 필요한 만큼만 묶는다'))
        g=K.HOLE['inset']-K.HOLE['pad']/2
        if g<.4: o.append(('확인',f'고정 구멍의 고리가 보드 끝에서 {g:.2f} mm: V-cut 레일에는 0.4 이상','board.json 의 hole.pad 를 줄인다'))
    return o
def shape():   # 부품 모양: 핀 간격, 뒷면 부품, 삽입 부품의 핀 수
    P=load('pcb_parts.json') or []; P=P if isinstance(P,list) else list(P.values()); o={}
    for c in P:
        q=[p for p in c['pads'] if p.get('layer')!=12]; d=min((math.hypot(a['x']-b['x'],a['y']-b['y'])*.0254 for i,a in enumerate(q) for b in q[:i] if a['n']!=b['n']),default=9)
        th=len(c['pads'])-len(q); o[c['ref']]=(round(d,2),c['layer'],th if th>len(q) else 0,min((min(p['pad'][1:3])*.0254 for p in q if p.get('pad') and all(isinstance(v,(int,float)) for v in p['pad'][1:3])),default=9),len(q))
    return o
if __name__=='__main__':
    A=[a for a in sys.argv[1:] if a.isdigit()]; qty=int(A[0]) if A else 5; R=parts(); I=lookup(set(R.values()),'--cached' in sys.argv); S=shape(); G=collections.defaultdict(list); [G[c].append(r) for r,c in sorted(R.items())]
    name=lambda c:f"{I[c]['model']}({','.join(G[c][:3])}{'…' if len(G[c])>3 else ''})"; X=[c for c in G if I[c]]; miss=[c for c in G if not I[c]]; out=[]; why=[]
    bga=lambda c:'BGA' in (I[c]['fp'] or '').upper(); lead=[c for c in X if re.search(r'BGA|QFN|DFN|LGA|SON',(I[c]['fp'] or '').upper())]
    for c in X:
        if I[c]['std']: why.append('Standard 전용 부품 '+name(c))
        if re.search(r'\b(0201|01005)\b',I[c]['fp'] or ''): why.append('0402 보다 작은 부품 '+name(c))
        s=[S[r] for r in G[c] if r in S and S[r][4]>3]
        if s and min(t[0] for t in s)<(.495 if bga(c) else .395): why.append(f'핀 간격 {min(t[0] for t in s)} {name(c)}')
        if bga(c) and s and min(t[3] for t in s)<=.25: out.append(('추가',f'볼 패드 {min(t[3] for t in s):.2f}: ENIG 필수 {name(c)}','볼 패드 0.25 초과로'))
    if any(S[r][1]==2 for r in R if r in S): why.append('뒷면에도 부품이 있다')
    if K.NL not in(2,4,6): why.append(f'{K.NL}층')
    if qty>50: why.append(f'{qty}장(Economic 은 50장까지)')
    std=bool(why); T=STD if std else ECO; ext=[c for c in X if I[c]['lib']=='Extended']; feed=len(X) if std else len(ext)
    if why: out.append(('추가','조립이 Standard 로 정해진다: '+'; '.join(why),'모두 바꿀 수 있으면 Economic 이 된다'))
    out+=pcb(std)
    e=[c for c in ext if re.match(r'(R|C|LED|RN|L|D)\d',G[c][0])]
    if e and not std: out.append(('추가',f"Extended 인 저항·커패시터·코일·다이오드 {len(e)}종 ${ECO['feeder']*len(e):.2f}: "+', '.join(map(name,e)),'같은 값의 Basic·Preferred 가 있는지 본다'))
    for c in X:
        n=len(G[c])*qty
        if (I[c]['stock'] or 0)<n*10: out.append(('확인',f"재고 {I[c]['stock']}개, 필요 {n}개 {name(c)}",'먼저 확보하거나 대체품을 정한다'))
    ok=K.J.get('cost_ok',[]); out=[('정함',a,b) if k=='추가' and any(w in a for w in ok) else (k,a,b) for k,a,b in out]
    print(f'{K.NAME} {K.REV}: {K.W:g} x {K.HT:g} mm {K.NL}층, 부품 {len(X)}종 {sum(len(G[c]) for c in X)}개, {qty}장')
    for k,t in(('추가','비용이 더 붙는 것(사용자에게 묻는다)'),('정함','비용이 붙지만 이미 정한 것'),('확인','견적에서 확인할 것')): q=[v for v in out if v[0]==k]; print(t,len(q)); [print('  ',a,'→',b) for _,a,b in q]
    if X:
        th=[r for r in R if r in S and S[r][2]]; nx=sum(len(G[c]) for c in lead)*qty; f=[('셋업',T['setup']),('스텐실',T['stencil']),(f'부품 거치 {feed}종',T['feeder']*feed)]
        if std: f.append(('고정 틀',tier(FIX,qty)))
        if th: f.append((f"손납땜 {','.join(th)}",HAND+JOINT*qty*sum(S[r][2] for r in th)))
        if nx: f.append((f'X-ray 최대 {nx}개',nx*tier(XRAY,nx)))   # BGA 는 반드시, QFN·DFN 은 부품에 따라
        f.append(('부품 위치 확인',CONFIRM)); print(f"조립 고정 비용 어림({'Standard' if std else 'Economic'}) ${sum(v for _,v in f):.2f}:",', '.join(f'{k} {v:.2f}' for k,v in f))
        c=sorted(((I[c]['price']*len(G[c]),c) for c in X),reverse=True); print(f'부품 값 어림(한 장) ${sum(v for v,_ in c):.2f}, 큰 것:',', '.join(f'{name(k)} {v:.2f}' for v,k in c[:4]))
    if miss: print(f'점검이 끝나지 않았다. 조회하지 못한 부품 {len(miss)}종:',', '.join(f"{c}({G[c][0]})" for c in miss)); sys.exit(1)
