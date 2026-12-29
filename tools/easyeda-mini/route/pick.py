"""씨앗별 결과(build/nr_*.json) 가운데 아랫면 선이 짧고 비아가 적은 것을 골라 build/routes_raw.json 으로 쓴다. run.py 다음, tidy.py 앞에 돌린다"""
import sys,json,math,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import run,plan,rt
U,_,_=run.build(); T=[]
for i in range(16):
    s,v,b=run.collect(U,rt.B+f'nr_{i}.json'); L=lambda l,n=None:sum(math.hypot(a[2]-a[4],a[3]-a[5]) for a in s if a[1]==l and(n is None or a[0]==n))
    lb=max(math.hypot(a[2]-a[4],a[3]-a[5]) for a in s if a[1]==2); T.append((round(L(2)+.8*len(v)+sum(max(0,math.hypot(a[2]-a[4],a[3]-a[5])-6)*2 for a in s if a[1]==2)+L(2,'+3V3'),1),i+1,round(L(1)),round(L(2)),len(v),round(lb,1),round(L(2,'+3V3'),1),round(L(2,'+5V'),1),len(plan.under(s,v,0)),len(b)))
T.sort(); print('점수 씨앗 윗면 아랫면 비아 긴아랫선 3V3아래 5V아래 쌍아래'); [print(*t) for t in T[:8]]
k=T[0][1]-1; s,v,b=run.collect(U,rt.B+f'nr_{k}.json'); json.dump(dict(segs=s,vias=v,bad=b),open(rt.B+'routes_raw.json','w')); print('고름',k+1)
