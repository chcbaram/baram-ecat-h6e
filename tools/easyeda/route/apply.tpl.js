// 배선 적용. NEW(이번 결과)와 OLD(지난번에 넣은 것)를 비교해 바뀐 선/비아만 바꾼다. 사용자가 그린 선은 그대로 둔다
const NEW=/*NEW*/,OLD=/*OLD*/;const PCB='9998d4808fec54c5';
const cur=await eda.dmt_SelectControl.getCurrentDocumentInfo();if(cur.uuid!==PCB)return {abort:cur};
// 저장할 때 좌표가 반올림되므로 0.15 mil 안이면 같은 것으로 본다
const T=.15,n1=(a,b)=>Math.abs(a-b)<=T;const g=a=>{const m=new Map();for(const x of a){const k=x[0]+'|'+(x.length>5?x[1]:'v');if(!m.has(k))m.set(k,[]);m.get(k).push(x)}return m};
const sl=(a,b)=>n1(a[6],b[6])&&(n1(a[2],b[2])&&n1(a[3],b[3])&&n1(a[4],b[4])&&n1(a[5],b[5])||n1(a[2],b[4])&&n1(a[3],b[5])&&n1(a[4],b[2])&&n1(a[5],b[3])),sv=(a,b)=>n1(a[1],b[1])&&n1(a[2],b[2]);
const hasL=(m,x)=>(m.get(x[0]+'|'+x[1])||[]).some(y=>sl(x,y)),hasV=(m,x)=>(m.get(x[0]+'|v')||[]).some(y=>sv(x,y));
const rdL=async()=>(await eda.pcb_PrimitiveLine.getAll()).filter(l=>[1,2,15,16].includes(l.getState_Layer())).map(l=>[l.getState_Net()||'',l.getState_Layer(),l.getState_StartX(),l.getState_StartY(),l.getState_EndX(),l.getState_EndY(),l.getState_LineWidth(),l.getState_PrimitiveId()]);
const rdV=async()=>(await eda.pcb_PrimitiveVia.getAll()).map(v=>[v.getState_Net()||'',v.getState_X(),v.getState_Y(),0,v.getState_PrimitiveId()]);
const L=await rdL(),V=await rdV(),vk=a=>a.map(v=>[v[0],v[1],v[2],0,'']);
const nl=g(NEW.segs),nv=g(vk(NEW.vias)),ol=g(OLD.segs),ov=g(vk(OLD.vias)),cl=g(L),cv=g(V);
const dL=L.filter(x=>hasL(ol,x)&&!hasL(nl,x)),dV=V.filter(x=>hasV(ov,x)&&!hasV(nv,x));const uL=L.filter(x=>!hasL(ol,x)&&!hasL(nl,x)),uV=V.filter(x=>!hasV(ov,x)&&!hasV(nv,x));
const aL=NEW.segs.filter(x=>!hasL(cl,x)),aV=NEW.vias.filter(x=>!hasV(cv,x));const dl=dL.map(x=>x[7]),dv=dV.map(x=>x[4]);
const res={have:[L.length,V.length],del:[dl.length,dv.length],add:[aL.length,aV.length],userOwn:[uL.length,uV.length],user:uL.slice(0,6).map(x=>x.slice(0,7)),gone:[OLD.segs.filter(x=>!hasL(cl,x)).length,OLD.vias.filter(x=>!hasV(cv,x)).length],err:[]};
if(/*DRY*/false)return res;
try{await eda.pcb_Document.stopCalculatingRatline()}catch(e){}
if(dl.length)await eda.pcb_PrimitiveLine.delete(dl);if(dv.length)await eda.pcb_PrimitiveVia.delete(dv);
for(const v of aV){try{await eda.pcb_PrimitiveVia.create(v[0],v[1],v[2],v[3],v[4])}catch(e){res.err.push(String(e.message).slice(0,80))}}
for(const s of aL){try{await eda.pcb_PrimitiveLine.create(s[0],s[1],s[2],s[3],s[4],s[5],s[6],false)}catch(e){res.err.push(String(e.message).slice(0,80))}}
try{await eda.pcb_Document.startCalculatingRatline()}catch(e){}
const keepU=new Set([...uL.map(x=>x[7]),...uV.map(x=>x[4])]);const L2=await rdL(),V2=await rdV();
await eda.sys_FileSystem.saveFileToFileSystem('/Users/hancheol/hdd/git/baram-ecat-h6e/tools/easyeda/build/route_applied.json',new Blob([JSON.stringify({segs:L2.filter(x=>!keepU.has(x[7])).map(x=>x.slice(0,7)),vias:V2.filter(x=>!keepU.has(x[4])).map(x=>x.slice(0,3))})]));
res.now=[L2.length,V2.length];res.save=await eda.pcb_Document.save();res.err=res.err.slice(0,5);return res;
