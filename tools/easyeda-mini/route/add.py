"""이미 배선된 보드에 새 부품의 넷만 잇는다. 보드의 선과 신호 비아는 그대로 둔다. python3 route/add.py [씨앗 수] [초]
먼저 route/export.js, readback.py. 결과: build/routes.json(스티칭 비아 제외), build/route_applied.json(지금 보드). 다음은 check.py, pour.py 4 keep
스티칭 비아 = 선에 닿지 않고 패드 위에도 없는 GND 비아. 새 선을 막지 않게 빼고 배선하고, pour.py 가 쓸 수 있는 것을 되돌린다"""
import sys,os,json,math,subprocess
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import rt,plan,run,adopt
NEW=plan.NEW; R=json.load(open(rt.B+'routes_board.json')); P=plan.P
def loose(v):
    if v[0]!='GND': return False
    if any(s[0]=='GND' and min(math.hypot(s[2]-v[1],s[3]-v[2]),math.hypot(s[4]-v[1],s[5]-v[2]))<.05 for s in R['segs']): return False
    return not any(p.net=='GND' and abs(p.x-v[1])<p.hw and abs(p.y-v[2])<p.hh for p in P)
if __name__=='__main__':
    n=int(sys.argv[1]) if len(sys.argv)>1 else 8; T=sys.argv[2] if len(sys.argv)>2 else '20'
    (hs,hv),hand=plan.added(R); 
    plan.segs[:]=[list(s) for s in R['segs']]+hs; plan.vias[:]=[list(v) for v in R['vias'] if not loose(v)]+hv
    print('스티칭 비아',len(R['vias'])-len(plan.vias),'남긴 비아',len(plan.vias))
    mine=[p for p in P if p.ref in NEW]; nets={p.net for p in mine if p.net and p.net!='GND'}-hand
    plan.AUTOGND_SKIP={p.name for p in P if p.ref not in NEW}
    keep=lambda u:(u[0]=='GND' and 'GND' not in hand and u[8].split()[-1].split('.')[0] in NEW) or u[0] in nets
    # 이미 이어진 넷(전원)은 새 패드와 나머지, 두 묶음으로만 본다
    old=run.build.__globals__; U0=[]
    src=open(run.__file__).read(); a="        if len(gs)>1: U.append((n,plan.CLS.get(n,0)"; assert src.count(a)==1
    src=src.replace(a,"        gs=MERGE(n,q,gs)\n"+a).replace("    COST=plan.COST+","    U=[u for u in U if KEEPU(u)]\n    COST=plan.COST+",1).replace("    o=[f'{rt.W2} {rt.H2}'","    U=[u for u in U if KEEPU(u)]\n    o=[f'{rt.W2} {rt.H2}'",1)
    ns=dict(__name__='run_add',__file__=run.__file__); exec(compile(src,run.__file__,'exec'),ns)
    idx={id(p):i for i,p in enumerate([p for p in P if 1 in p.L or 2 in p.L])}
    def merge(n,q,gs):
        k={f'p {idx[id(p)]}' for p in q if p.ref in NEW}; a=[g for g in gs if any(x in k for x in g)]; b=[x for g in gs if not any(x in k for x in g) for x in g]
        return a+([b] if b else [])
    ns['MERGE'],ns['KEEPU']=merge,keep
    U,a,b=ns['build'](); print('단위',[u[8] for u in U],'격자',a,b)
    ps=[subprocess.Popen([rt.B+'nr',rt.B+'nr.in',rt.B+f'nr_{i}.json',str(i+1),T],stdout=open(rt.B+f'nr_{i}.log','w')) for i in range(n)]
    for p in ps: p.wait()
    c=[]
    for i in range(n):
        d=json.load(open(rt.B+f'nr_{i}.json')); s,v,bad=ns['collect'](U,rt.B+f'nr_{i}.json'); s,v=s[len(plan.segs):],v[len(plan.vias):]
        c.append((len(bad),len(v)+sum(math.hypot(x[4]-x[2],x[5]-x[3])*(1 if x[1]==1 else 2) for x in s)/10,i,s,v,bad)); print('씨앗',i+1,'문제',bad,'비아',len(v),'윗면',round(sum(math.hypot(x[4]-x[2],x[5]-x[3]) for x in s if x[1]==1),1),'아랫면',round(sum(math.hypot(x[4]-x[2],x[5]-x[3]) for x in s if x[1]==2),1))
    c.sort(key=lambda x:x[:3]); _,_,i,s,v,bad=c[0]; print('고른 씨앗',i+1)
    # 새 선의 직각만 45도로 다듬는다. 기존 선은 plan.segs(손배선)로 두어 tidy.py 가 건드리지 않고, 건드렸으면 멈춘다
    json.dump(dict(segs=plan.segs+s,vias=plan.vias+v,bad=[]),open(rt.B+'routes_raw.json','w')); K=lambda x:(x[0],x[1],*[round(t,3) for t in x[2:7]]); fixed={K(x) for x in plan.segs}
    import tidy
    T=json.load(open(rt.B+'routes.json')); lost=[x for x in fixed-{K(x) for x in T['segs']}]; print('다듬기에서 바뀐 기존 선',len(lost),lost[:6])
