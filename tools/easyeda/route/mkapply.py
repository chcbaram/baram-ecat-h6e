"""routes.json → build/route_apply.js, route_dry.js. 적용하면 route_applied.json(우리가 넣은 것 목록)이 저장되고 다음 적용의 기준이 된다"""
import json,os,sys
B=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/build/'; H=os.path.dirname(os.path.abspath(__file__))+'/'
r=json.load(open(sys.argv[1])); new=dict(segs=[[s['net'],s['layer'],s['x1'],s['y1'],s['x2'],s['y2'],s['w']] for s in r['segs']],vias=[[v['net'],v['x'],v['y'],v['h'],v['d']] for v in r['vias']])
old=json.load(open(B+'route_applied.json')) if os.path.exists(B+'route_applied.json') else dict(segs=[],vias=[])
json.dump(new,open(B+'route_new.json','w')); t=open(H+'apply.tpl.js').read()
for n,d in(('route_apply.js','false'),('route_dry.js','true')): open(B+n,'w').write(t.replace('/*NEW*/',json.dumps(new,ensure_ascii=False)).replace('/*OLD*/',json.dumps(old,ensure_ascii=False)).replace('/*DRY*/false',d))
print('선',len(new['segs']),'비아',len(new['vias']),'이전',len(old['segs']),len(old['vias']))
