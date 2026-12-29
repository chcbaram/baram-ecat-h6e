# -*- coding: utf-8 -*-
"""build/routes_final.json 을 그대로 보드에 넣을 파일(build/route_apply.js, route_dry.js)을 만든다. python3 route/apply.py
pour.py 는 스티칭 비아를 다시 고르므로, 폭처럼 일부만 바꿀 때는 이것을 쓴다."""
import json,os,sys
H=os.path.dirname(os.path.abspath(__file__))+'/'; sys.path.insert(0,os.path.dirname(H[:-1])); sys.argv=sys.argv[:1]
import board as K
B=os.path.dirname(H[:-1])+'/build/'; W,Hh=K.W,K.HT; m=.0254; X=lambda x:round((x+W/2)/m,3); Y=lambda y:round((y-Hh/2)/m,3)
R=json.load(open(B+'routes_final.json')); old=json.load(open(B+'route_applied.json'))
new=dict(segs=[[s[0],s[1],X(s[2]),Y(s[3]),X(s[4]),Y(s[5]),round(s[6]/m,3)] for s in R['segs']],vias=[[v[0],'v',X(v[1]),Y(v[2]),round(v[4]/m,3),round(v[3]/m,3)] for v in R['vias']])
t=K.render(open(H+'apply.tpl.js',encoding='utf-8').read())
for n,d in(('route_apply.js','false'),('route_dry.js','true')): open(B+n,'w').write(t.replace('/*NEW*/',json.dumps(new,ensure_ascii=False)).replace('/*OLD*/',json.dumps(old,ensure_ascii=False)).replace('/*DRY*/false',d))
print('선',len(new['segs']),'비아',len(new['vias']),'이전',len(old['segs']),len(old['vias']))
