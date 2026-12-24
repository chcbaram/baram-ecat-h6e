"""새 결과에서 꼭 바뀌어야 하는 넷만 새 경로로 두고 나머지는 이전 경로로 되돌린다.
python3 route/least.py <새 pf.json> <이전 배선 warm.txt> <출력 접두어>  → <접두어>.json, <접두어>R.json"""
import json,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import pf,check,model
new=json.load(open(sys.argv[1])); L=open(sys.argv[2]).read().split('\n'); n=int(L[0]); i=1; old=[]
for _ in range(n):
    ok,a,b=map(int,L[i].split()); i+=1; seg=[]; via=[]
    for _ in range(a): q=L[i].split(); i+=1; seg.append([int(q[0])]+[[float(q[j]),float(q[j+1])] for j in range(2,len(q),2)])
    for _ in range(b): via.append([float(v) for v in L[i].split()]); i+=1
    old.append(dict(seg=seg,via=via) if ok else None)
U=new['units']; assert len(U)==n; use=[o is not None for o in old]; M=model.build(); out=sys.argv[3]
while 1:
    json.dump(dict(left=0,units=[dict(u,**old[k]) if use[k] else u for k,u in enumerate(U)]),open(out+'.json','w')); pf.merge(out+'.json',out+'R.json'); bad,op,loose=check.run(json.load(open(out+'R.json')),False,M)
    c={q.u for b in bad for q in b[2:] if getattr(q,'u',None) is not None and use[q.u]}
    if not c: break
    for k in c: use[k]=False
nm=lambda k:pf.nets[U[k]['net']]
print(sys.argv[1].split('/')[-1],'새 경로',use.count(False),'위반',len(bad),'열린 넷',len(op),sorted({nm(k) for k in range(n) if not use[k]}))
