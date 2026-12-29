"""스티칭 비아, 동박 면, EasyEDA 적용 스크립트. python3 route/pour.py [격자 mm]
build/routes.json -> build/routes_final.json, build/route_dry.js, build/route_apply.js, build/route_pour.js"""
import sys,os,json,math
STEP=float(sys.argv[1]) if len(sys.argv)>1 else 4.0; KEEP='keep' in sys.argv   # keep: 보드에 있는 스티칭 비아를 그대로 두고 못 쓰게 된 것만 뺀다
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); H=os.path.dirname(os.path.abspath(__file__))+'/'
import rt,plan
from rt import W2,H2
sys.argv=['x',rt.B+'routes.json']; import check as C
R=C.R; P=plan.P; Z=dict(plan.ZONES)
sys.path.insert(0,os.path.dirname(H[:-1])+'/pcb'); import place
SILK=[place.tbb(t) for t in place.txt]+([place.LB] if place.LB else [])   # 글자와 로고 위에는 찍지 않는다
def edge(x,y,A): return min(C.sd((x,y),A[i-1],A[i]) for i in range(len(A)))
def free(x,y,out,r=.225,h=.1,wide=False):
    if abs(x)>W2-.75 or abs(y)>H2-.75: return False
    if any(a-r-.1<x<c+r+.1 and b-r-.1<y<d+r+.1 for a,b,c,d in SILK): return False
    for n,z in plan.ZONES:   # 좁은 전원 영역은 뚫지 않는다. 넓은 영역(plan.WIDE)은 안쪽이면 허용
        e=edge(x,y,z)
        if e<.45 or n not in plan.WIDE and C.inP(x,y,z) and not(wide and e>=.8): return False
    for s in R['segs']:
        if C.sd((x,y),(s[2],s[3]),(s[4],s[5]))-s[6]/2-r<(.2 if s[0]!='GND' else -9): return False
    for p in P:
        if p.ref=='MH':
            if math.hypot(x-p.x,y-p.y)<rt.K.HOLE['pad']/2+.6: return False
            continue
        if C.padd(p,(x,y),(x,y))-r<.2: return False
    for v in R['vias']+out:
        if math.hypot(v[1]-x,v[2]-y)<(1.4 if v[0]=='GND' else .45+h+v[3]/2+.03): return False
    for a,b,q in plan.PEGS:
        if math.hypot(a-x,b-y)-q-h<.5: return False
    return True
out=[]; nx,ny=int((2*W2-2)/STEP),int((2*H2-2)/STEP)
if KEEP:
    own=[(v[1],v[2]) for v in R['vias']]; lost=[]
    for v in json.load(open(rt.B+'route_applied.json'))['vias']:
        x,y=round(rt.X(v[2]),3),round(rt.Y(v[3]),3)
        if v[0]!='GND' or any(math.hypot(a-x,b-y)<.01 for a,b in own) or round(v[4]*.0254,2)!=.45: continue
        (out.append(['GND',x,y,.2,.45]) if free(x,y,out,wide=True) else lost.append((x,y)))
    print('그대로 둔 스티칭 비아',len(out),'뺀 것',lost)
for j in range(0 if KEEP else ny+1):
    for i in range(nx+1):
        c=(1-W2+i*STEP,1-H2+j*STEP); hit=None
        for r in range(0,8):
            for a in range(0,8 if r else 1):
                q=(round(c[0]+r*.2*math.cos(a*math.pi/4),2),round(c[1]+r*.2*math.sin(a*math.pi/4),2))
                if free(*q,out): hit=q; break
            if hit: break
        if hit: out.append(['GND',*hit,.2,.45])
# 비아가 없어 떠 버리는 L1 구역과, GND 비아가 멀리 있는 곳을 채운다. 폭이 넉넉한(가장자리에서 0.8 이상) 전원 영역은 지나가도 된다
import numpy as np
from scipy import ndimage as ni
Q=.1; A2,B2=W2-.4,H2-.4; gx=np.arange(-A2,A2+Q/2,Q); gy=np.arange(-B2,B2+Q/2,Q); GX,GY=np.meshgrid(gx,gy); block=np.zeros(GX.shape,bool)
def near(x0,y0,x1,y1,m): return slice(max(0,int((y0-m+B2)/Q)),max(0,int((y1+m+B2)/Q)+2)),slice(max(0,int((x0-m+A2)/Q)),max(0,int((x1+m+A2)/Q)+2))
CL=.254
for s in R['segs']:
    if s[1]!=1 or s[0]=='GND': continue
    x0,x1=sorted((s[2],s[4])); y0,y1=sorted((s[3],s[5])); m=CL+s[6]/2; w=near(x0,y0,x1,y1,m); a,b=GX[w],GY[w]; dx,dy=s[4]-s[2],s[5]-s[3]; L=dx*dx+dy*dy or 1; k=np.clip(((a-s[2])*dx+(b-s[3])*dy)/L,0,1); block[w]|=np.hypot(a-s[2]-k*dx,b-s[3]-k*dy)<m
for p in P:
    if 1 not in p.L or p.net=='GND': continue
    w=near(p.x-p.hw,p.y-p.hh,p.x+p.hw,p.y+p.hh,CL); block[w]|=np.hypot(np.maximum(0,abs(GX[w]-p.x)-p.hw),np.maximum(0,abs(GY[w]-p.y)-p.hh))<CL
for v in R['vias']:
    if v[0]!='GND': m=.2+v[4]/2; w=near(v[1],v[2],v[1],v[2],m); block[w]|=np.hypot(GX[w]-v[1],GY[w]-v[2])<m
lab,n=ni.label(ni.binary_opening(~block,iterations=1)); size=ni.sum(np.ones_like(lab),lab,range(1,n+1))*Q*Q
gv=[(v[1],v[2]) for v in R['vias']+out if v[0]=='GND']; D=np.full(GX.shape,99.); has=set(); add=[]
def mark(x,y): np.minimum(D,np.hypot(GX-x,GY-y),out=D); has.add(int(lab[int(round((y+B2)/Q)),int(round((x+A2)/Q))]))
for x,y in gv: mark(x,y)
def best(mask,far):   # 가장 멀고 넓은 곳부터 놓을 수 있는 자리를 찾는다
    j=np.flatnonzero(mask&(D>far))
    for q in j[np.argsort(-(np.minimum(D.flat[j],4)+3*np.minimum(room.flat[j],.6)))][:4000]:
        x,y=round(float(GX.flat[q]),2),round(float(GY.flat[q]),2)
        if free(x,y,out+add,wide=True): return x,y
room=ni.distance_transform_edt(~block)*Q; fail=[]
for i in range(1,n+1):
    if size[i-1]<.4 or i in has: continue
    q=best((lab==i)&(room>.1),0)
    if q: add.append(['GND',*q,.2,.45]); mark(*q)
    else: w=lab==i; fail.append((round(float(size[i-1]),2),round(float(GX[w].mean()),1),round(float(GY[w].mean()),1)))
while True:
    q=best((lab>0)&(room>.25)&(abs(GX)<W2-1.5)&(abs(GY)<H2-1.5),2.8)
    if not q: break
    add.append(['GND',*q,.2,.45]); mark(*q)
out+=add; print('빈 구역 비아',len(add),'비아를 넣지 못한 구역(넓이, 자리)',fail)
R['vias']+=out; json.dump(R,open(rt.B+'routes_final.json','w')); print('스티칭 비아',len(out))
m=.0254; new=dict(segs=[[s[0],s[1],rt.UX(s[2]),rt.UY(s[3]),rt.UX(s[4]),rt.UY(s[5]),round(s[6]/m,3)] for s in R['segs']],vias=[[v[0],'v',rt.UX(v[1]),rt.UY(v[2]),round(v[4]/m,3),round(v[3]/m,3)] for v in R['vias']])
f=rt.B+'route_applied.json'; old=json.load(open(f)) if os.path.exists(f) else dict(segs=[],vias=[]); t=rt.K.render(open(H+'apply.tpl.js',encoding='utf-8').read())
for n,d in(('route_apply.js','false'),('route_dry.js','true')): open(rt.B+n,'w').write(t.replace('/*NEW*/',json.dumps(new,ensure_ascii=False)).replace('/*OLD*/',json.dumps(old,ensure_ascii=False)).replace('/*DRY*/false',d))
print('선',len(new['segs']),'비아',len(new['vias']),'이전',len(old['segs']),len(old['vias']))
e=.4; k=max(0,rt.K.CORNER-.4); BD=[(-W2+e+k,-H2+e),(W2-e-k,-H2+e),(W2-e,-H2+e+k),(W2-e,H2-e-k),(W2-e-k,H2-e),(-W2+e+k,H2-e),(-W2+e,H2-e-k),(-W2+e,-H2+e+k)]   # 보드 모서리 반지름을 따라 귀를 딴다
PO=[('GND',1,BD,'GND_TOP',0),('GND',2,BD,'GND_BOT',0)]
if rt.K.NL>2: PO+=[('GND',15,BD,'GND_IN1',0)]+[(n,16,z if n!='+3V3' else BD,'L3_'+n,i) for i,(n,z) in enumerate(plan.ZONES)]
if rt.K.NL==6: PO+=[('GND',17,BD,'GND_IN3',0),('GND',18,BD,'GND_IN4',0)]
pol=lambda z:[rt.UX(z[0][0]),rt.UY(z[0][1]),'L']+[v for x,y in z[1:]+z[:1] for v in(rt.UX(x),rt.UY(y))]
open(rt.B+'route_pour.js','w').write(rt.K.render('''const P=%s,PCB='{{PCB}}',o={del:0,made:[]};const tab=await eda.dmt_EditorControl.openDocument(PCB);await eda.dmt_EditorControl.activateDocument(tab);await new Promise(r=>setTimeout(r,800));
if((await eda.dmt_SelectControl.getCurrentDocumentInfo()).uuid!==PCB)return {abort:'PCB 가 활성 문서가 아님'};
const N=new Set(P.map(p=>p[3])),old=(await eda.pcb_PrimitivePour.getAll()).filter(p=>N.has(p.getState_PourName()));if(old.length){await eda.pcb_PrimitivePour.delete(old.map(p=>p.getState_PrimitiveId()));o.del=old.length}
for(const [net,l,src,name,pr] of P){const g=eda.pcb_MathPolygon.createPolygon(src),p=await eda.pcb_PrimitivePour.create(net,l,g,'solid',false,name,pr,5,false);o.made.push([name,p&&p.getState_PourPriority()])}
o.re=(await eda.pcb_PrimitivePour.rebuildAllCopperRegions()).length;const PD=(await eda.pcb_PrimitivePoured.getAll()).map(p=>({pour:p.getState_PourPrimitiveId(),fills:p.getState_PourFills().map(x=>({id:x.id,fill:x.fill,lw:x.lineWidth,path:x.path?.getSource?.()??x.path}))}));
const pp=(await eda.pcb_PrimitivePour.getAll()).map(p=>[p.getState_PrimitiveId(),p.getState_PourName(),p.getState_Layer(),p.getState_Net(),p.getState_LineWidth(),p.getState_PourPriority()]);
await eda.sys_FileSystem.saveFileToFileSystem('{{BUILD}}poured.json',new Blob([JSON.stringify({pp,out:PD})]));o.fills=PD.map(x=>x.fills.length);o.save=await eda.pcb_Document.save();return o;''')%json.dumps([[n,l,pol(z),nm,pr] for n,l,z,nm,pr in PO],ensure_ascii=False))
