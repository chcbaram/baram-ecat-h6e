"""바뀌는 넷을 줄여 가는 탐색. python3 route/least_search.py <in.txt> <이전 배선 warm.txt> <least.py 결과 pf.json> <출력 접두어> [초]
좋은 해의 새 경로 일부를 이전 경로로 되돌려 다시 풀고 least.py 로 줄이는 일을 반복한다"""
import sys,os,json,subprocess,random,time,re
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__)); B=os.path.dirname(H)+'/build/'; inp,oldf,start,out=sys.argv[1:5]; T=float(sys.argv[5]) if len(sys.argv)>5 else 50; t0=time.time()
def rd(f):
    L=open(f).read().split('\n'); n=int(L[0]); i=1; r=[]
    for _ in range(n): _,a,b=map(int,L[i].split()); r.append(L[i:i+1+a+b]); i+=1+a+b
    return r
old=rd(oldf)
def enc(u): return [f"1 {len(u['seg'])} {len(u['via'])}"]+[f"{s[0]} {len(s)-1} "+' '.join(f'{x} {y}' for x,y in s[1:]) for s in u['seg']]+[f'{x} {y}' for x,y in u['via']]
nets=json.load(open(B+'pf_nets.json'))
def cost(f):
    U=json.load(open(f))['units']; ch=[k for k,u in enumerate(U) if [l for l in enc(u)[1:]]!=old[k][1:]]; ov=[int(o[0].split()[2]) for o in old]
    nv=sum(len(U[k]['via'])-ov[k] for k in ch); kv=sum(max(0,len(U[k]['via'])-ov[k]) for k in ch if nets[U[k]['net']].startswith(('VDD_','PHY','XTAL','+3V3A')))
    return round(len(ch)+.7*nv+8*kv,1),ch,U          # 바뀐 수 + 늘어난 비아(아날로그 넷은 크게)
pool=[(cost(f)[0],f) for f in start.split(',')]; c0=sorted(pool)[0]; print('시작',c0[0],flush=True)
def one(i):
    while time.time()-t0<T-9:
        random.seed(time.time_ns()+i); best=random.choice(sorted(pool)[:3])[1]; n,ch,U=cost(best); f=f'{out}{i}_{int((time.time()-t0)*100)}'
        rs=set(k for k in ch if random.random()<random.choice((.25,.5,.75,1))); W=[str(len(U))]
        for k,u in enumerate(U): W+=old[k] if k in rs else enc(u)
        open(f+'w.txt','w').write('\n'.join(W)+'\n')
        subprocess.run([B+'pf2',inp,f+'.json',str(random.randrange(10**6)),'4000','5',random.choice('5 7 10'.split()),random.choice('.05 .1 .2'.split()),'1.3',random.choice('10 20 40 60'.split()),random.choice('.25 .35'.split()),f+'w.txt'],capture_output=True)
        ok=os.path.exists(f+'.json') and json.load(open(f+'.json'))['left']==0
        if ok:
            r=subprocess.run([sys.executable,H+'/least.py',f+'.json',oldf,f+'L'],capture_output=True,text=True).stdout
            if '위반 0 열린 넷 0' in r:
                c=cost(f+'L.json')[0]
                if c<sorted(pool)[0][0]: print(c,f.split('/')[-1],'%.0fs'%(time.time()-t0),flush=True)
                pool.append((c,f+'L.json'))
        for x in('w.txt','.json'):
            if os.path.exists(f+x): os.remove(f+x)
with ThreadPoolExecutor(12) as e: list(e.map(one,range(12)))
b=sorted(pool)[0]; print('시도',len(pool)-1,'최소',b); r=cost(b[1]); print(len(r[1]),sorted({json.load(open(B+'pf_nets.json'))[r[2][k]['net']] for k in r[1]}))
