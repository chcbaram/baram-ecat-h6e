"""동박 면과 GND 스티칭 비아. python3 route/pour.py <routes.json> <routes_final.json> → 스티칭 비아를 더하고 build/route_pour.js 를 만든다"""
import json,math,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import model,check; from zones import *
m=.0254
def stitch(R,step=4.0):
    Q=check.shapes(model.build(),R); out=[]; near={}
    for q in Q:
        for gx in range(int(q.bb[0]//4),int(q.bb[2]//4)+1):
            for gy in range(int(q.bb[1]//4),int(q.bb[3]//4)+1): near.setdefault((gx,gy),[]).append(q)
    def free(x,y):
        v=check.S('via','GND',{1,2,15,16},[(x,y)],.225,False,'s',.2)
        if not check.inside((x,y),BOARD) or min(check.sd((x,y),(x,y),BOARD[i-1],BOARD[i]) for i in range(len(BOARD)))<.35: return False
        for w in(V5,SOC):                                   # 전원 구역 경계 근처와 안쪽은 피한다
            if check.inside((x,y),w): return False
        for gx in(-1,0,1):
            for gy in(-1,0,1):
                for q in near.get((int(x//4)+gx,int(y//4)+gy),[]):
                    d=check.dist(v,q)
                    if q.hole and math.dist((x,y),check.mid(q))-.1-q.hole/2<.5: return False
                    if d<(.3 if q.k=='pad' else .2): return False
        return all(math.dist((x,y),o)>1.5 for o in out)
    n=int(90/step)+1; k=int(68.58/step)+1
    for j in range(k):
        for i in range(n):
            c=(1.2+i*step,1.2+j*step); best=None
            for r in range(0,9):
                for a in range(0,12 if r else 1):
                    p=(round(c[0]+r*.2*math.cos(a*math.pi/6),2),round(c[1]+r*.2*math.sin(a*math.pi/6),2))
                    if free(*p): best=p; break
                if best: break
            if best: out.append(best)
    return out
if __name__=='__main__':
    R=json.load(open(sys.argv[1])); A=stitch(R,float(sys.argv[3]) if len(sys.argv)>3 else 6.5); R['vias']+=[dict(net='GND',x=round(x/m,3),y=round(-y/m,3),d=17.717,h=7.874) for x,y in A]; json.dump(R,open(sys.argv[2],'w')); print('스티칭 비아',len(A))
    P=[('GND',1,BOARD,'GND_TOP',0),('GND',2,BOARD,'GND_BOT',0),('GND',15,BOARD,'GND_IN1',0),('+5V',16,V5,'5V_IN2',0),('VDD_SOC',16,SOC,'SOC_IN2',1),('+3V3',16,BOARD,'3V3_IN2',2)]
    pol=lambda z:[round(z[0][0]/m,3),round(-z[0][1]/m,3),'L']+[round(v,3) for x,y in z[1:]+z[:1] for v in(x/m,-y/m)]
    js='''const P=%s;const o={del:0,made:[]};const cur=await eda.dmt_SelectControl.getCurrentDocumentInfo();if(cur.uuid!=='9998d4808fec54c5')return {abort:cur};
const N=new Set(P.map(p=>p[3]));const old=(await eda.pcb_PrimitivePour.getAll()).filter(p=>N.has(p.getState_PourName()));if(old.length){await eda.pcb_PrimitivePour.delete(old.map(p=>p.getState_PrimitiveId()));o.del=old.length}
for(const [net,l,src,name,pr] of P){const g=eda.pcb_MathPolygon.createPolygon(src);const p=await eda.pcb_PrimitivePour.create(net,l,g,'solid',false,name,pr,5,false);o.made.push([name,p&&p.getState_PourPriority()])}
o.re=(await eda.pcb_PrimitivePour.rebuildAllCopperRegions()).length;const PD=(await eda.pcb_PrimitivePoured.getAll()).map(p=>({pour:p.getState_PourPrimitiveId(),fills:p.getState_PourFills().map(x=>({id:x.id,fill:x.fill,lw:x.lineWidth,path:x.path?.getSource?.()??x.path}))}));
const pp=(await eda.pcb_PrimitivePour.getAll()).map(p=>[p.getState_PrimitiveId(),p.getState_PourName(),p.getState_Layer(),p.getState_Net(),p.getState_LineWidth(),p.getState_PourPriority()]);
await eda.sys_FileSystem.saveFileToFileSystem('/Users/hancheol/hdd/git/baram-ecat-h6e/tools/easyeda/build/poured.json',new Blob([JSON.stringify({pp,out:PD})]));o.fills=PD.map(x=>x.fills.length);
o.save=await eda.pcb_Document.save();return o;'''%json.dumps([[n,l,pol(z),nm,pr] for n,l,z,nm,pr in P])
    open(model.B+'route_pour.js','w').write(js)
