"""EasyEDA 에서 내보낸 build/route_board.json 의 선·비아를 build/routes_board.json(mm)으로. check.py, poured.py 의 입력"""
import sys,os,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import rt
d=json.load(open(rt.B+'route_board.json')); X,Y=rt.X,rt.Y
json.dump(dict(segs=[[t['net'],t['layer'],X(t['x1']),Y(t['y1']),X(t['x2']),Y(t['y2']),round(t['w']*.0254,4)] for t in d['tracks']],vias=[[v['net'],X(v['x']),Y(v['y']),round(v['h']*.0254,3),round(v['d']*.0254,3)] for v in d['vias']]),open(rt.B+'routes_board.json','w'))
