"""짧은 시도를 여러 시드로 돌려 검사까지 통과한 배선을 찾는다. python3 route/search.py <이전 pf 결과> <그때 넷 목록> <출력 접두어> [전체 초] [시도당 초]"""
import sys,os,json,subprocess,time,itertools,random
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__)); B=os.path.dirname(H)+'/build/'; prev,nets,out=sys.argv[1:4]; T=float(sys.argv[4]) if len(sys.argv)>4 else 50; t=sys.argv[5] if len(sys.argv)>5 else '11'
py=lambda *a:subprocess.run([sys.executable,H+'/'+a[0],*a[1:]],capture_output=True,text=True).stdout
print(py('pf.py','in',out+'in.txt'),open(prev).read(0) if not prev.endswith('w.txt') else '',end='')
if prev.endswith('w.txt'): open(out+'warm.txt','w').write(open(prev).read())      # 중간 결과에서 이어 간다
else: print(py('pf.py','warm',prev,nets,out+'warm.txt'),end='')
P=[a for a in itertools.product(('5','6','7','8','10'),('.05','.1','.2'),('1.3',),('10','20','30','40','60'),('.25','.35'))]; random.seed(int(time.time())); random.shuffle(P); t0=time.time(); good=[]; best=[999]
pool=[(998,out+'warm.txt')]
def one(i):
    if time.time()-t0>T-float(t) or len(good)>=4: return
    a=P[i%len(P)]; f=f'{out}{i}'; w=random.choice(sorted(pool)[:4])[1]
    subprocess.run([B+'pf2',out+'in.txt',f+'.json',str(1000+i),'4000',t,*a,w],capture_output=True)
    n=json.load(open(f+'.json'))['left']; best[0]=min(best[0],n)
    if n:                                   # 좋은 중간 결과는 다음 시도의 출발점이 된다
        if n<=sorted(pool)[:4][-1][0]: py('pf.py','warm',f+'.json',B+'pf_nets.json',f+'w.txt'); pool.append((n,f+'w.txt'))
        os.remove(f+'.json'); return
    py('pf.py','out',f+'.json',f+'R.json'); c=py('check.py',f+'R.json').strip().split('\n'); p=py('planes.py',f+'R.json').strip().split('\n')
    print(i,a,c[-1],'|',p[-1],'%.0fs'%(time.time()-t0),*(c[:-1]+p[:-1])[:3],sep='  ',flush=True)
    if '위반 0 ' in c[-1] and '열린 넷 0 ' in c[-1] and p[-1].endswith(' 0'): good.append(f)
    else: py('pf.py','warm',f+'.json',B+'pf_nets.json',f+'w.txt'); pool.append((1,f+'w.txt'))
with ThreadPoolExecutor(13) as e: list(e.map(one,range(400)))
print('통과',good,'중간 결과',sorted(pool)[:4],'최소 남음',best[0])
