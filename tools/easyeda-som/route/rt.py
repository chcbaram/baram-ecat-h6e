"""배선 공통: build/route_board.json 을 mm(원점 = 보드 중심, 위가 +y, place.py 와 같다) 모양으로 읽는다. 간격·연결·중심 검사와 그림"""
import json,math,os,sys,collections
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import board as K
B,W2,H2=K.B,K.EX,K.EY
X=lambda v:round(v*.0254-W2,4); Y=lambda v:round(v*.0254+H2,4); UX=lambda x:round((x+W2)/.0254,3); UY=lambda y:round((y-H2)/.0254,3)
class Pad:
    def __init__(s,ref,num,net,x,y,hw,hh,L,kind,poly,hole): s.ref,s.num,s.net,s.x,s.y,s.hw,s.hh,s.L,s.kind,s.poly,s.hole=ref,num,net,x,y,hw,hh,L,kind,poly,hole; s.name=ref+'.'+num
    def __repr__(s): return f'{s.name}[{s.net}]({s.x:.2f},{s.y:.2f} {2*s.hw:.2f}x{2*s.hh:.2f})'
def load():
    d=json.load(open(B+'route_board.json')); des={c['id']:c['des'] for c in d['comps']}; out=[]
    for p in d['pads']:
        # 부품에 없는 패드: MH 는 구멍, JP 는 JTAG 패드
        ref=next((des[p['id'][:k]] for k in range(len(p['id'])-1,0,-1) if p['id'][:k] in des),'MH' if p['layer']==12 and not p['net'] else 'JP'); raw=p['raw']; L=set(K.CU) if p['layer']==12 else {p['layer']}; hole=0; poly=None; x,y=X(p['x']),Y(p['y'])
        if raw[0]=='POLYGON':
            q=[v for v in raw[1] if not isinstance(v,str)]; P=[(X(q[i]),Y(q[i+1])) for i in range(0,len(q)-1,2)]; xs=[a for a,_ in P]; ys=[b for _,b in P]; x,y=round((min(xs)+max(xs))/2,4),round((min(ys)+max(ys))/2,4); hw,hh=(max(xs)-min(xs))/2,(max(ys)-min(ys))/2; kind='rect'
        else:
            w,h=raw[1],raw[2]
            if p['layer']==12 and w<8: w/=.0254
            hw,hh=w*.0127,h*.0127; kind='rect' if raw[0]=='RECT' else 'oval'
            if round(p['rot']/90)%2: hw,hh=hh,hw
            assert abs(p['rot']/90-round(p['rot']/90))<1e-6,p
        if p['layer']==12: k=p['holeRaw']; hole=max(k[1:])*.0254 if k[1]>3 else max(k[1:])
        out.append(Pad(ref,p['num'],p['net'],x,y,hw,hh,L,kind,poly,hole))
    return out
if __name__=='__main__':
    P=load(); print(len(P),[p for p in P if p.hole]); print(collections.Counter(p.kind for p in P))
def pin_axis(p):   # 가늘고 긴 IC·커넥터 핀의 긴 방향: 1 가로, 2 세로, 0 해당 없음. 선은 이 방향으로만 드나든다. SOT-23 처럼 넓은 핀(0.6)은 옆으로 나가도 된다
    a,b=sorted((p.hw,p.hh)); return 0 if not p.ref.startswith(('U','CN')) or 2*a>.55 or b/a<1.4 else 1 if p.hw>p.hh else 2
