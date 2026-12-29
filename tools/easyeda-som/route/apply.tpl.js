// 배선 적용. NEW(이번 결과)와 OLD(지난번에 넣은 것)를 비교해 바뀐 선/비아만 바꾼다. 사용자가 그린 선은 그대로 둔다. 단위 mil
const NEW=/*NEW*/,OLD=/*OLD*/;const PCB='{{PCB}}';
const tab=await eda.dmt_EditorControl.openDocument(PCB);await eda.dmt_EditorControl.activateDocument(tab);await new Promise(r=>setTimeout(r,800));
const cur=await eda.dmt_SelectControl.getCurrentDocumentInfo();if(cur.uuid!==PCB)return {abort:cur};
const T=.15,n1=(a,b)=>Math.abs(a-b)<=T,g=a=>{const m=new Map();for(const x of a){const k=x[0]+'|'+x[1];if(!m.has(k))m.set(k,[]);m.get(k).push(x)}return m};
// 선 [넷,층,x1,y1,x2,y2,폭,id], 비아 [넷,'v',x,y,지름,구멍,id]
const sl=(a,b)=>n1(a[6],b[6])&&(n1(a[2],b[2])&&n1(a[3],b[3])&&n1(a[4],b[4])&&n1(a[5],b[5])||n1(a[2],b[4])&&n1(a[3],b[5])&&n1(a[4],b[2])&&n1(a[5],b[3])),sv=(a,b)=>n1(a[2],b[2])&&n1(a[3],b[3])&&n1(a[4],b[4]);
const has=(m,x)=>(m.get(x[0]+'|'+x[1])||[]).some(y=>x[1]==='v'?sv(x,y):sl(x,y));
const rdL=async()=>(await eda.pcb_PrimitiveLine.getAll()).filter(l=>[1,2,15,16,17,18].includes(l.getState_Layer())).map(l=>[l.getState_Net()||'',l.getState_Layer(),l.getState_StartX(),l.getState_StartY(),l.getState_EndX(),l.getState_EndY(),l.getState_LineWidth(),l.getState_PrimitiveId()]);
const rdV=async()=>(await eda.pcb_PrimitiveVia.getAll()).map(v=>[v.getState_Net()||'','v',v.getState_X(),v.getState_Y(),v.getState_Diameter(),v.getState_HoleDiameter(),v.getState_PrimitiveId()]);
const L=await rdL(),V=await rdV(),nl=g(NEW.segs),nv=g(NEW.vias),ol=g(OLD.segs),ov=g(OLD.vias),cl=g(L),cv=g(V);
// EasyEDA 가 패드 중심에서 나눈 조각: 넷·층·폭이 같고 양 끝이 우리 선 위에 있으면 우리 것이다
const onS=(px,py,s)=>{const dx=s[4]-s[2],dy=s[5]-s[3],q=dx*dx+dy*dy,k=q?Math.max(0,Math.min(1,((px-s[2])*dx+(py-s[3])*dy)/q)):0;return Math.hypot(px-s[2]-k*dx,py-s[3]-k*dy)<=T};
const part=(m,x)=>(m.get(x[0]+'|'+x[1])||[]).some(s=>n1(s[6],x[6])&&onS(x[2],x[3],s)&&onS(x[4],x[5],s));
const dL=L.filter(x=>(has(ol,x)||part(ol,x))&&!has(nl,x)),dV=V.filter(x=>has(ov,x)&&!has(nv,x)),uL=L.filter(x=>!has(ol,x)&&!has(nl,x)&&!part(ol,x)&&!part(nl,x)),uV=V.filter(x=>!has(ov,x)&&!has(nv,x));
const aL=NEW.segs.filter(x=>!has(cl,x)),aV=NEW.vias.filter(x=>!has(cv,x)),dl=dL.map(x=>x[7]),dv=dV.map(x=>x[6]);
const res={have:[L.length,V.length],del:[dl.length,dv.length],add:[aL.length,aV.length],userOwn:[uL.length,uV.length],user:uL.slice(0,6).map(x=>x.slice(0,7)),gone:[OLD.segs.filter(x=>!has(cl,x)).length,OLD.vias.filter(x=>!has(cv,x)).length],err:[]};
if(/*DRY*/false)return res;
try{await eda.pcb_Document.stopCalculatingRatline()}catch(e){}
if(dl.length)await eda.pcb_PrimitiveLine.delete(dl);if(dv.length)await eda.pcb_PrimitiveVia.delete(dv);
for(const v of aV){try{await eda.pcb_PrimitiveVia.create(v[0],v[2],v[3],v[5],v[4])}catch(e){res.err.push(String(e.message).slice(0,80))}}
for(const s of aL){try{await eda.pcb_PrimitiveLine.create(s[0],s[1],s[2],s[3],s[4],s[5],s[6],false)}catch(e){res.err.push(String(e.message).slice(0,80))}}
try{await eda.pcb_Document.startCalculatingRatline()}catch(e){}
const keep=new Set([...uL.map(x=>x[7]),...uV.map(x=>x[6])]),L2=await rdL(),V2=await rdV();
await eda.sys_FileSystem.saveFileToFileSystem('{{BUILD}}route_applied.json',new Blob([JSON.stringify({segs:L2.filter(x=>!keep.has(x[7])).map(x=>x.slice(0,7)),vias:V2.filter(x=>!keep.has(x[6])).map(x=>x.slice(0,6))})]));
res.now=[L2.length,V2.length];res.save=await eda.pcb_Document.save();res.err=res.err.slice(0,5);return res;
