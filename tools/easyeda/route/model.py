"""build/route_board.json(EasyEDA 에서 읽은 것) + zones.py → build/route_model.json (엔진 입력, mil, y 위가 +)"""
import json,math,os,sys
B=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/build/'; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from zones import ZONES
mil=lambda v:v/.0254; pt=lambda p:[round(mil(p[0]),3),round(-mil(p[1]),3)]
# 풋프린트 안의 비도금 고정 홀(부품 좌표 mil, 반지름)
NPTH={'CN1':[(-225,-78.545,64.961),(225,-78.545,64.961)],'CN2':[(-225,-78.545,64.961),(225,-78.545,64.961)],'USB1':[(-114.17,47.465,11.811),(114.17,47.465,11.811)],'USB2':[(-114.17,47.465,11.811),(114.17,47.465,11.811)]}
def build(tracks=None,vias=None):
    d=json.load(open(B+'route_board.json')); ref={c['id']:c for c in d['comps']}; pads=[]
    for p in d['pads']:
        c=next((ref[p['id'][:n]] for n in range(16,len(p['id'])) if p['id'][:n] in ref),None); raw=p['raw']; w,h=raw[1],raw[2] if len(raw)>2 else 0; hole=None
        if p['layer']==12:
            if raw[0] in('ELLIPSE','OVAL') and w<6: w/=.0254      # mm 화면에서 첫 치수만 mm 로 읽히는 문제
            k=p['holeRaw']; hw=k[1]; hh=k[2] if len(k)>2 and k[2] else k[1]; hole=dict(d=max(hw,hh),w=hw,h=hh,type=k[0],rot=p['rot'])
        o=dict(comp=c['des'] if c else 'MH',num=p['num'],id=p['id'],x=p['x'],y=p['y'],rot=p['rot'],layer=p['layer'],shape='RECT' if raw[0]=='POLYGON' else raw[0],w=w,h=h,r=0,net=p['net'],hole=hole,plated=True)
        if raw[0]=='POLYGON':
            q=raw[1][0] if isinstance(raw[1][0],list) else raw[1]; xy=[v for v in q if not isinstance(v,str)]; a=math.radians(p['rot'])
            P=[(xy[i],xy[i+1]) for i in range(0,len(xy)-1,2)]; o['poly']=[list(q) for q in P]       # EasyEDA 가 이미 보드 좌표로 준다
            if o['poly'][0]==o['poly'][-1]: o['poly'].pop()
            o['w']=max(x for x,_ in P)-min(x for x,_ in P); o['h']=max(y for _,y in P)-min(y for _,y in P)
        pads.append(o)
    cut=[]
    for c in d['comps']:
        for x,y,r in NPTH.get(c['des'],[]):
            a=math.radians(c['angle']); cx=c['x']+x*math.cos(a)-y*math.sin(a); cy=c['y']+x*math.sin(a)+y*math.cos(a)
            cut.append([[round(cx+r*math.cos(t*math.pi/12),3),round(cy+r*math.sin(t*math.pi/12),3)] for t in range(24)])
    dp={q['name']:dict(p=q['positiveNet'],n=q['negativeNet']) for q in d['diff']}
    nets=sorted({p['net'] for p in pads if p['net']}); w,h=mil(90),mil(68.58); r=mil(2); ol=[]
    for cx,cy,a0 in((w-r,-r,0),(r,-r,90),(r,-h+r,180),(w-r,-h+r,270)): ol+=[[round(cx+r*math.cos(math.radians(a0+t*15)),3),round(cy+r*math.sin(math.radians(a0+t*15)),3)] for t in range(7)]
    n=[]
    for k in nets:
        q=next((a for a in dp if k in dp[a].values()),None); n.append(dict(name=k,type=None,diff=q,positive=bool(q and dp[q]['p']==k),eqlen=None))
    return dict(unit='mil',canvasUnit='mil',source='baram',outline=ol,cutouts=cut,bbox=[0,-h,w,0],layers=[dict(id=1,name='Top',type='TOP'),dict(id=15,name='Inner1',type='PLANE'),dict(id=16,name='Inner2',type='PLANE'),dict(id=2,name='Bottom',type='BOTTOM')],
        comps=[dict(id=c['id'],des=c['des'],x=c['x'],y=c['y'],layer=1,angle=c['angle'],npads=sum(p['comp']==c['des'] for p in pads)) for c in d['comps']],pads=pads,nets=n,diffpairs=dp,eqlen={},rules=dict(source_unit='mm->mil',track=dict(d=dict(default=True,layers={'1':[4.02,5,100]})),via=dict(minRadius=8.858,defRadius=8.858,maxRadius=20,minInner=3.937,defInner=3.937,maxInner=10)),
        tracks=tracks if tracks is not None else d['tracks'],arcs=[],vias=vias if vias is not None else d['vias'],pours=[],fills=[],planes=[dict(layer=l,net=k,poly=[pt(q) for q in z]) for l,k,z in ZONES],regions=[],notes=[],warnings=[])
if __name__=='__main__':
    m=build(); json.dump(m,open(B+'route_model.json','w')); 
    import collections; print('패드',len(m['pads']),'넷',len(m['nets']),'홀',[(round(c[0][0]*.0254-0,1),round(-c[0][1]*.0254,1)) for c in m['cutouts']],collections.Counter(p['comp']=='MH' for p in m['pads']))
