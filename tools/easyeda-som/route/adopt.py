"""사용자가 EasyEDA 에서 고친 배선을 기준으로 삼는다. build/routes_board.json(readback.py 결과) -> routes.json, routes_final.json, route_applied.json
이 뒤로 plan.py·run.py 를 다시 돌리면 사용자가 고친 선이 없어진다. 조금 고칠 때는 보드의 선만 직접 바꾼다."""
import sys,os,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import rt
R=json.load(open(rt.B+'routes_board.json')); m=.0254
for f in('routes.json','routes_final.json'): json.dump(R,open(rt.B+f,'w'))
json.dump(dict(segs=[[s[0],s[1],rt.UX(s[2]),rt.UY(s[3]),rt.UX(s[4]),rt.UY(s[5]),round(s[6]/m,3)] for s in R['segs']],vias=[[v[0],'v',rt.UX(v[1]),rt.UY(v[2]),round(v[4]/m,3),round(v[3]/m,3)] for v in R['vias']]),open(rt.B+'route_applied.json','w'),ensure_ascii=False)
print('기준으로 삼은 선',len(R['segs']),'비아',len(R['vias']))
