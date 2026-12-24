"""manual.py → 엔진이 고정으로 받는 선/비아(mil). build/route_pre.json"""
import json,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from manual import T,V; import model
k=1/.0254
segs=[dict(net=n,layer=l,x1=round(a[0]*k,3),y1=round(-a[1]*k,3),x2=round(b[0]*k,3),y2=round(-b[1]*k,3),w=round(w*k,3)) for n,l,w,P in T for a,b in zip(P,P[1:]) if a!=b]
vias=[dict(net=n,x=round(x*k,3),y=round(-y*k,3),d=17.717,h=7.874) for n,x,y in V]
R=dict(segs=segs,vias=vias); json.dump(R,open(model.B+'route_pre.json','w'))
M=model.build([dict(s,id=str(i)) for i,s in enumerate(segs)],[dict(s,id='v%d'%i) for i,s in enumerate(vias)]); json.dump(M,open(model.B+'route_model.json','w'))
