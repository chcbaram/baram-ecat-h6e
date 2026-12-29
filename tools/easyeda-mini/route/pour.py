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
SILK=[place.tbb(t) for t in place.txt]+([place.LB] if place.LB else [])+[place.geom(r)[0] for r in plan.NEW]   # 글자와 로고, 나중에 넣은 부품의 실크 위에는 찍지 않는다
import numpy as np
from scipy import ndimage as ni
# 스티칭 비아를 둘 수 있는 자리를 0.1 mm 격자 지도로 만든다(비아 0.3/0.45: 2층 견적의 기본 옵션). 2층용: 전원 영역은 없다
assert not plan.ZONES; Q=.1; r=.225; h=.15
A2,B2=W2-.4,H2-.4; gx=np.arange(-A2,A2+Q/2,Q); gy=np.arange(-B2,B2+Q/2,Q); GX,GY=np.meshgrid(gx,gy); OK=(abs(GX)<=W2-.75)&(abs(GY)<=H2-.75)
def near(x0,y0,x1,y1,m): return slice(max(0,int((y0-m+B2)/Q)),max(0,int((y1+m+B2)/Q)+2)),slice(max(0,int((x0-m+A2)/Q)),max(0,int((x1+m+A2)/Q)+2))
def dseg(w,s):
    a,b=GX[w],GY[w]; dx,dy=s[4]-s[2],s[5]-s[3]; L=dx*dx+dy*dy or 1; k=np.clip(((a-s[2])*dx+(b-s[3])*dy)/L,0,1); return np.hypot(a-s[2]-k*dx,b-s[3]-k*dy)
def dpad(w,p):
    if p.kind=='oval' and abs(p.hw-p.hh)<1e-6: return np.hypot(GX[w]-p.x,GY[w]-p.y)-p.hw
    return np.hypot(np.maximum(0,abs(GX[w]-p.x)-p.hw),np.maximum(0,abs(GY[w]-p.y)-p.hh))
for a,b,c,d in SILK: w=near(a,b,c,d,r+.1); OK[w]&=~((GX[w]>a-r-.1)&(GX[w]<c+r+.1)&(GY[w]>b-r-.1)&(GY[w]<d+r+.1))
for a,b,c,d in plan.VOID: OK&=~((GX>a-.7)&(GX<c+.7)&(GY>b-.7)&(GY<d+.7))
for s_ in R['segs']:
    m=.205+r+s_[6]/2; w=near(min(s_[2],s_[4]),min(s_[3],s_[5]),max(s_[2],s_[4]),max(s_[3],s_[5]),m)
    if s_[0]!='GND': OK[w]&=dseg(w,s_)>=m
for p in P:
    if p.ref=='MH': OK&=np.hypot(GX-p.x,GY-p.y)>=rt.mhr(p)+.4; continue
    w=near(p.x-p.hw,p.y-p.hh,p.x+p.hw,p.y+p.hh,r+.21); OK[w]&=dpad(w,p)>=r+.205
def avoid(v): m=1.4 if v[0]=='GND' else .45+h+v[3]/2+.03; w=near(v[1],v[2],v[1],v[2],m); OK[w]&=np.hypot(GX[w]-v[1],GY[w]-v[2])>=m
for v in R['vias']: avoid(v)
for a,b,q in plan.PEGS: OK&=np.hypot(GX-a,GY-b)>=q+h+.5
if KEEP:   # 나중에 더하는 비아는 모든 부품의 실크 바깥에만 둔다(있던 비아는 아래 hit 로 따로 본다)
    for b in(place.geom(k)[0] for k in place.pos): w=near(*b,r); OK[w]&=~((GX[w]>b[0]-r)&(GX[w]<b[2]+r)&(GY[w]>b[1]-r)&(GY[w]<b[3]+r))
out=[]; add=[]; nx,ny=int((2*W2-2)/STEP),int((2*H2-2)/STEP)
def put(L,i): v=['GND',round(float(GX.flat[i]),2),round(float(GY.flat[i]),2),.3,.45]; L.append(v); avoid(v); return v[1:3]
if KEEP:
    own=[(v[1],v[2]) for v in R['vias']]; lost=[]
    def hit(x,y):   # 있던 비아는 격자가 아니라 실제 거리로 본다: 글자·새 부품 실크에 닿거나 다른 넷과 0.152 보다 가까우면 뺀다
        c=(x,y); g=r+.152-1e-3
        if any(math.hypot(max(a-x,x-c_,0),max(b-y,y-d,0))<r for a,b,c_,d in SILK): return True
        if any(s_[0]!='GND' and C.sd(c,(s_[2],s_[3]),(s_[4],s_[5]))-s_[6]/2<g for s_ in R['segs']) or any(math.hypot(v[1]-x,v[2]-y)<(v[4]/2+g if v[0]!='GND' else .75-1e-3) for v in R['vias']): return True
        return any(p.ref!='MH' and p.net!='GND' and C.padd(p,c,c)<g for p in P)
    for v in json.load(open(rt.B+'route_applied.json'))['vias']:
        x,y=round(rt.X(v[2]),3),round(rt.Y(v[3]),3)
        if v[0]!='GND' or any(math.hypot(a-x,b-y)<.01 for a,b in own) or round(v[4]*.0254,2)!=.45: continue
        if not hit(x,y): out.append(['GND',x,y,.3,.45]); avoid(out[-1])
        else: lost.append((x,y))
    print('그대로 둔 스티칭 비아',len(out),'뺀 것',lost)
for j in range(0 if KEEP else ny+1):
    for i in range(nx+1):
        cx,cy=1-W2+i*STEP,1-H2+j*STEP; d=np.where(OK,np.hypot(GX-cx,GY-cy),9); k=int(d.argmin())
        if d.flat[k]<=1.4: put(out,k)
# 비아가 없어 떠 버리는 구역(윗면, 아랫면)과 GND 비아가 멀리 있는 곳을 채운다
CL=.254; fail=[]; LAB={}
def layer(l):
    block=np.zeros(GX.shape,bool)
    for a,b,c,d in plan.VOID: block|=(GX>a)&(GX<c)&(GY>b)&(GY<d)
    for s_ in R['segs']:
        if s_[1]==l and s_[0]!='GND': m=CL+s_[6]/2; w=near(min(s_[2],s_[4]),min(s_[3],s_[5]),max(s_[2],s_[4]),max(s_[3],s_[5]),m); block[w]|=dseg(w,s_)<m
    for p in P:
        if l in p.L and p.net!='GND': w=near(p.x-p.hw,p.y-p.hh,p.x+p.hw,p.y+p.hh,CL); block[w]|=dpad(w,p)<CL
    for v in R['vias']:
        if v[0]!='GND': m=.2+v[4]/2; w=near(v[1],v[2],v[1],v[2],m); block[w]|=np.hypot(GX[w]-v[1],GY[w]-v[2])<m
    lab,n=ni.label(ni.binary_opening(~block,iterations=1)); return lab,n,ni.sum(np.ones_like(lab),lab,range(1,n+1))*Q*Q,ni.distance_transform_edt(~block)*Q
D=np.full(GX.shape,99.); mark=lambda x,y: np.minimum(D,np.hypot(GX-x,GY-y),out=D)
idx=lambda x,y:(min(GX.shape[0]-1,max(0,int(round((y+B2)/Q)))),min(GX.shape[1]-1,max(0,int(round((x+A2)/Q)))))
for v in R['vias']+out:
    if v[0]=='GND': mark(v[1],v[2])
def best(mask,room,far):
    m=mask&OK&(D>far)
    if not m.any(): return None
    return int(np.where(m,np.minimum(D,4)+3*np.minimum(room,.6),-1).argmax())
for l in(1,2):
    lab,n,size,room=LAB[l]=layer(l); has={int(lab[idx(v[1],v[2])]) for v in R['vias']+out+add if v[0]=='GND'}|{int(lab[idx(p.x,p.y)]) for p in P if p.net=='GND' and p.hole}
    for i in range(1,n+1):
        if size[i-1]<.4 or i in has: continue
        k=best((lab==i)&(room>.1),room,0)
        if k is not None: mark(*put(add,k))
        else: w=lab==i; fail.append((l,round(float(size[i-1]),2),round(float(GX[w].mean()),1),round(float(GY[w].mean()),1)))
lab,n,size,room=LAB[1]
while True:
    k=best((lab>0)&(room>.25)&(abs(GX)<W2-1.5)&(abs(GY)<H2-1.5),room,2.8)
    if k is None: break
    mark(*put(add,k))
out+=add; print('빈 구역 비아',len(add),'비아를 넣지 못한 구역(넓이, 자리)',fail)
R['vias']+=out; json.dump(R,open(rt.B+'routes_final.json','w')); print('스티칭 비아',len(out))
m=.0254; new=dict(segs=[[s[0],s[1],rt.UX(s[2]),rt.UY(s[3]),rt.UX(s[4]),rt.UY(s[5]),round(s[6]/m,3)] for s in R['segs']],vias=[[v[0],'v',rt.UX(v[1]),rt.UY(v[2]),round(v[4]/m,3),round(v[3]/m,3)] for v in R['vias']])
f=rt.B+'route_applied.json'; old=json.load(open(f)) if os.path.exists(f) else dict(segs=[],vias=[]); t=rt.K.render(open(H+'apply.tpl.js',encoding='utf-8').read())
for n,d in(('route_apply.js','false'),('route_dry.js','true')): open(rt.B+n,'w').write(t.replace('/*NEW*/',json.dumps(new,ensure_ascii=False)).replace('/*OLD*/',json.dumps(old,ensure_ascii=False)).replace('/*DRY*/false',d))
print('선',len(new['segs']),'비아',len(new['vias']),'이전',len(old['segs']),len(old['vias']))
e=.4; k=max(0,rt.K.CORNER-.4); BD=[(-W2+e+k,-H2+e),(W2-e-k,-H2+e),(W2-e,-H2+e+k),(W2-e,H2-e-k),(W2-e-k,H2-e),(-W2+e+k,H2-e),(-W2+e,H2-e-k),(-W2+e,-H2+e+k)]   # 보드 모서리 반지름을 따라 귀를 딴다
for a,b,c,d in plan.VOID:   # 오른쪽 끝의 빈 자리를 도려낸다. 꼭짓점은 외곽을 도는 순서 그대로 두고 오른쪽 변 가운데에만 끼운다
    i=max(k for k,q in enumerate(BD) if q[0]>0 and q[1]<b); assert BD[i+1][0]>0 and BD[i+1][1]>d; BD=BD[:i+1]+[(W2-e,b),(a,b),(a,d),(W2-e,d)]+BD[i+1:]
def crossed(z):   # 스스로 엇갈린 외곽은 면을 엉뚱하게 가른다
    o=lambda p,q,r:(q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0]); n=len(z)
    return [(i,j) for i in range(n) for j in range(i+2,n) if (i or j<n-1) and o(z[i],z[(i+1)%n],z[j])*o(z[i],z[(i+1)%n],z[(j+1)%n])<0 and o(z[j],z[(j+1)%n],z[i])*o(z[j],z[(j+1)%n],z[(i+1)%n])<0]
assert not crossed(BD),crossed(BD)
PO=[('GND',1,BD,'GND_TOP',0),('GND',2,BD,'GND_BOT',0)]
if rt.K.NL>2: PO+=[('GND',15,BD,'GND_IN1',0)]+[(n,16,z,'L3_'+n,i) for i,(n,z) in enumerate(plan.ZONES)]+[('GND',16,BD,'GND_IN2',len(plan.ZONES))]
if rt.K.NL==6: PO+=[('GND',17,BD,'GND_IN3',0),('GND',18,BD,'GND_IN4',0)]
pol=lambda z:[rt.UX(z[0][0]),rt.UY(z[0][1]),'L']+[v for x,y in z[1:]+z[:1] for v in(rt.UX(x),rt.UY(y))]
open(rt.B+'route_pour.js','w').write(rt.K.render('''const P=%s,PCB='{{PCB}}',o={del:0,made:[]};const tab=await eda.dmt_EditorControl.openDocument(PCB);await eda.dmt_EditorControl.activateDocument(tab);await new Promise(r=>setTimeout(r,800));
if((await eda.dmt_SelectControl.getCurrentDocumentInfo()).uuid!==PCB)return {abort:'PCB 가 활성 문서가 아님'};
const N=new Set(P.map(p=>p[3])),old=(await eda.pcb_PrimitivePour.getAll()).filter(p=>N.has(p.getState_PourName()));if(old.length){await eda.pcb_PrimitivePour.delete(old.map(p=>p.getState_PrimitiveId()));o.del=old.length}
for(const [net,l,src,name,pr] of P){const g=eda.pcb_MathPolygon.createPolygon(src),p=await eda.pcb_PrimitivePour.create(net,l,g,'solid',false,name,pr,5,false);o.made.push([name,p&&p.getState_PourPriority()])}
o.re=(await eda.pcb_PrimitivePour.rebuildAllCopperRegions()).length;const PD=(await eda.pcb_PrimitivePoured.getAll()).map(p=>({pour:p.getState_PourPrimitiveId(),fills:p.getState_PourFills().map(x=>({id:x.id,fill:x.fill,lw:x.lineWidth,path:x.path?.getSource?.()??x.path}))}));
const pp=(await eda.pcb_PrimitivePour.getAll()).map(p=>[p.getState_PrimitiveId(),p.getState_PourName(),p.getState_Layer(),p.getState_Net(),p.getState_LineWidth(),p.getState_PourPriority()]);
await eda.sys_FileSystem.saveFileToFileSystem('{{BUILD}}poured.json',new Blob([JSON.stringify({pp,out:PD})]));o.fills=PD.map(x=>x.fills.length);o.save=await eda.pcb_Document.save();return o;''')%json.dumps([[n,l,pol(z),nm,pr] for n,l,z,nm,pr in PO],ensure_ascii=False))
