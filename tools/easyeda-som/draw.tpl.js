// 큰 페이지는 MCP 의 2분 제한을 넘는다. 바로 돌려주고 끝나면 build/<PAGE>.done.json 에 결과를 쓴다
const P=/*DATA*/;const RUN=async()=>{
const FIX={};
const S=ms=>new Promise(r=>setTimeout(r,ms));const err=[];
let tab;for(let i=0;i<20&&!tab;i++){try{tab=await eda.dmt_EditorControl.openDocument(P.uuid)}catch(e){}if(!tab)await S(1000)}if(!tab)return {abort:'cannot open page'};
await eda.dmt_EditorControl.activateDocument(tab);const rdy=await eda.dmt_EditorControl.waitForDocumentReady(tab,30000);await S(1500);
const cur=await eda.dmt_SelectControl.getCurrentDocumentInfo();
const all=await eda.sch_PrimitiveComponent.getAll();
const isU1=c=>c.getState_ComponentType()==='part'&&c.getState_Designator()==='U1',hasU1=all.some(isU1);   // U1(MCU, 4유닛)은 setup/add_board.py 가 넣어 둔 것을 그대로 쓴다
if(!rdy||cur.uuid!==P.uuid||hasU1!==(P.name==='MCU')||!all.some(c=>c.getState_ComponentType()==='sheet'))return {abort:'active document mismatch',rdy,cur,hasU1,n:all.length};
// 바뀐 것만 고친다: 번호·부품(LCSC)이 같으면 부품을 남긴다(PCB 위치와 Lock 유지). 위치만 다르면 옮긴다.
const R=Math.round,ty=c=>c.getState_ComponentType(),pid=c=>c.getState_PrimitiveId();
const want=new Map(P.comps.map(c=>[c.ref,c])),keepC=new Map(),delC=[],moveC=[];
for(const c of all.filter(c=>ty(c)==='part'&&!isU1(c))){const r=c.getState_Designator(),w=want.get(r);
  if(!w||keepC.has(r)||(w.lcsc&&c.getState_SupplierId()!==w.lcsc)){delC.push(c);continue}
  keepC.set(r,c);if(R(c.getState_X())!==w.x||R(c.getState_Y())!==w.y||(c.getState_Rotation()-w.r)%360||!!c.getState_Mirror()!==!!w.m)moveC.push([c,w])}
const cnt=a=>{const m={};for(const k of a)m[k]=(m[k]||0)+1;return m};
const same=(a,b)=>{const x=cnt(a),y=cnt(b);return Object.keys({...x,...y}).every(k=>x[k]===y[k])};
const nets=all.filter(c=>['netflag','netport'].includes(ty(c))),key=(n,x,y)=>n+'@'+R(x)+','+R(y);
const netSame=same(nets.map(c=>key(c.getState_Net(),c.getState_X(),c.getState_Y())),[...P.flags.map(f=>key(f[1],f[2],f[3])),...P.ports.map(p=>key(p[0],p[1],p[2]))]);
// 선: EasyEDA 가 일직선 선을 합치므로 직선별로 덮는 구간을 합쳐 비교한다
const canon=L=>{const g={};for(const q of L)for(let i=0;i+3<q.length;i+=2){const [a,b,c,d]=q.slice(i,i+4).map(R);if(a===c&&b===d)continue;const k=a===c?'x'+a:'y'+b,v=a===c?[b,d]:[a,c];(g[k]=g[k]||[]).push([Math.min(...v),Math.max(...v)])}
  return Object.keys(g).sort().map(k=>{const o=[];for(const [a,b] of g[k].sort((p,q)=>p[0]-q[0])){const l=o[o.length-1];if(l&&a<=l[1])l[1]=Math.max(l[1],b);else o.push([a,b])}return k+':'+o.join(';')}).join('|')};
const ws=await eda.sch_PrimitiveWire.getAll(),flat=w=>{const l=w.getState_Line().flat(),o=[];for(let i=0;i+3<l.length;i+=4)o.push(l.slice(i,i+4));return o};   // [x1,y1,x2,y2, x1,y1,x2,y2, ...] 구간 나열
const wireSame=canon(ws.flatMap(flat))===canon(P.wires.map(w=>w.p));
const ts=await eda.sch_PrimitiveText.getAll();const txtSame=same(ts.map(t=>key(t.getState_Content(),t.getState_X(),t.getState_Y())),P.texts.map(t=>key(t[2],t[0],t[1])));
// 포트·전원 심볼과 글자는 달라진 것만 지우고 만든다
const diff=(have,wantK)=>{const m=cnt(wantK),del=[];for(const [k,o] of have){if(m[k]>0)m[k]--;else del.push(o)}return {del,left:m}};
const nd=diff(nets.map(c=>[key(c.getState_Net(),c.getState_X(),c.getState_Y()),c]),[...P.flags.map(f=>key(f[1],f[2],f[3])),...P.ports.map(p=>key(p[0],p[1],p[2]))]);
const td=diff(ts.map(t=>[key(t.getState_Content(),t.getState_X(),t.getState_Y()),t]),P.texts.map(t=>key(t[2],t[0],t[1])));
// 넷 이름: 자리를 정해 둔 것(labels)만 본다. [넷,x,y,회전]
const labs=async()=>{const L=P.labels||[];if(!L.length)return [];const A=(await eda.sch_PrimitiveAttribute.getAll()).filter(a=>a.getState_Key()==='Name'),W=await eda.sch_PrimitiveWire.getAll();
  return L.map(([n,x,y,r])=>{const w=W.find(w=>w.getState_Net()===n&&flat(w).some(([a,b,c,d])=>Math.min(a,c)<=x&&x<=Math.max(a,c)&&Math.min(b,d)<=y&&y<=Math.max(b,d))),a=w&&A.find(a=>a.getState_ParentPrimitiveId()===pid(w));
    return {n,x,y,r,a,ok:!!a&&R(a.getState_X())===R(x)&&R(a.getState_Y())===R(y)}})};
const labMove=(await labs()).filter(l=>!l.ok).map(l=>l.n+'@'+l.x+','+l.y);
const take=(m,k)=>m[k]>0?(m[k]--,true):false;
const redraw=!wireSame;
const plan={keep:keepC.size,del:delC.map(c=>c.getState_Designator()),move:moveC.map(m=>m[1].ref),add:[...want.keys()].filter(r=>!keepC.has(r)),netDel:nd.del.map(c=>c.getState_Net()+'@'+c.getState_X()+','+c.getState_Y()).slice(0,80),netSame,wireSame,txtSame,labMove};
if(P.dry)return {dry:true,...plan};
{if(redraw&&ws.length)await eda.sch_PrimitiveWire.delete(ws.map(pid));const d=[...delC,...nd.del].map(pid);if(d.length)await eda.sch_PrimitiveComponent.delete(d);
  for(const [c,w] of moveC)await eda.sch_PrimitiveComponent.modify(pid(c),{x:w.x,y:w.y,rotation:w.r,mirror:!!w.m})}
if(td.del.length)await eda.sch_PrimitiveText.delete(td.del.map(pid));
const base={projectId:cur.parentProjectUuid,schematicName:'{{SCH}}',pageName:P.name};
// 남아 있는 부품에서 이제 쓰는 핀의 NC 를 먼저 푼다 (NC 핀에는 배선이 생성되지 않는다)
{const nc=new Set(P.nc.map(n=>n[0]+'.'+n[1]));let k=0;
for(const c of [...all.filter(isU1),...keepC.values()])for(const p of await c.getAllPins())if(p.getState_NoConnected()&&!nc.has(c.getState_Designator()+'.'+p.getState_PinNumber())){
  if(!k++){await eda.sch_Document.save();await S(1500)}
  const r=await eda.sch_SourcePin.setNoConnect({...base,primitiveId:c.getState_PrimitiveId(),pinId:p.getState_PrimitiveId(),noConnect:false});if(!r||!r.ok)err.push(['nc off',p.getState_PinNumber(),JSON.stringify(r&&r.error)])}
if(k)await S(1500)}
const devs={};const ids=[...new Set(P.comps.filter(c=>!keepC.has(c.ref)).map(c=>c.lcsc))].filter(i=>!FIX[i]);
for(const i of ids){const r=/^C\d+$/.test(i)?await eda.lib_Device.getByLcscIds([i]):(await eda.lib_Device.search(i,'project')).filter(x=>x.name===i);   // C 번호가 아니면 프로젝트 라이브러리의 부품(setup/jtag_lib.js)
 if(r&&r[0])devs[i]=r[0];else err.push('nodev '+i)}
Object.assign(devs,FIX);
const made={};
for(const c of P.comps){try{
  let k=keepC.get(c.ref);if(k)k=await eda.sch_PrimitiveComponent.get(pid(k));
  else{k=await eda.sch_PrimitiveComponent.create(devs[c.lcsc],c.x,c.y,undefined,c.r,c.m,true,true);
  if(!k){err.push('nocreate '+c.ref);continue}
  k.setState_Designator(c.ref);if(c.nobom)k.setState_AddIntoBom(false);await k.done();made[c.ref]=k.getState_PrimitiveId()}
  const ps=await k.getAllPins();
  for(const p of ps){const n=p.getState_PinNumber(),e=c.pins[n];
    if(!e||Math.abs(e[0]-p.getState_X())>0.01||Math.abs(e[1]-p.getState_Y())>0.01)err.push(['pin',c.ref,n,e,p.getState_X(),p.getState_Y()]);}
  }catch(e){err.push(c.ref+' '+(e.message||JSON.stringify(e)))}}
for(const f of P.flags){if(!take(nd.left,key(f[1],f[2],f[3])))continue;try{await eda.sch_PrimitiveComponent.createNetFlag(f[0],f[1],f[2],f[3],f[4])}catch(e){err.push('flag '+f+' '+e.message)}}
for(const p of P.ports){if(!take(nd.left,key(p[0],p[1],p[2])))continue;try{const [n,x,y,s]=p;await eda.sch_PrimitiveComponent.createNetPort('IN',n,x,y,s==='L'?0:180,false)}catch(e){err.push('port '+p+' '+e.message)}}
if(redraw)for(const w of P.wires){try{const r=w.net?await eda.sch_PrimitiveWire.create(w.p,w.net):await eda.sch_PrimitiveWire.create(w.p);if(!r)err.push('wire '+w.p)}catch(e){err.push('wire '+w.p+' '+(e.message||JSON.stringify(e)))}}
for(const t of P.texts){if(!take(td.left,key(t[2],t[0],t[1])))continue;try{await eda.sch_PrimitiveText.create(t[0],t[1],t[2],0,null,null,t[3],false,false,false,3)}catch(e){err.push('text '+e.message)}}
if((P.labels||[]).length){await S(1500);for(const l of await labs()){if(l.ok)continue;if(!l.a){err.push('label '+l.n+' '+l.x+','+l.y);continue}
  try{await eda.sch_PrimitiveAttribute.modify(pid(l.a),{x:l.x,y:l.y,rotation:l.r})}catch(e){err.push('label '+l.n+' '+(e.message||JSON.stringify(e)))}}}
await S(800);await eda.sch_Document.save();await S(1500);
// No-Connect 는 저장된 뒤 소스 API 로만 적용된다 (canvas pin.done() 은 반영되지 않음)
let ncOk=0;
for(const c of await eda.sch_PrimitiveComponent.getAll()){if(c.getState_ComponentType()!=='part')continue;
  const want=P.nc.filter(n=>n[0]===c.getState_Designator()).map(n=>n[1]);
  for(const p of await c.getAllPins()){const n=p.getState_PinNumber();if(!want.includes(n)){if(p.getState_NoConnected())err.push(['stale nc',c.getState_Designator(),n]);continue}
    if(p.getState_NoConnected()){ncOk++;continue}
    const r=await eda.sch_SourcePin.setNoConnect({...base,primitiveId:c.getState_PrimitiveId(),pinId:p.getState_PrimitiveId(),noConnect:true});
    if(r&&r.ok)ncOk++;else err.push(['nc',c.getState_Designator(),n,JSON.stringify(r&&r.error)])}}
if(ncOk!==P.nc.length)err.push(['nc count',ncOk,P.nc.length]);
await S(1200);
await eda.dmt_EditorControl.zoomToAllPrimitives(tab);await S(1500);
const b=await eda.dmt_EditorControl.getCurrentRenderedAreaImage(tab);
await eda.sys_FileSystem.saveFileToFileSystem('/*OUT*/'+'/'+P.name+'.png',b);
return {err,...plan,made:Object.keys(made).length,nc:ncOk};
};
const fin=async r=>{await eda.sys_FileSystem.saveFileToFileSystem('/*OUT*/'+'/'+P.name+'.done.json',new Blob([JSON.stringify(r)]),undefined,true);return r};
const job=RUN().then(fin,e=>fin({fatal:String(e&&e.message||e)}));
return P.dry?await job:await Promise.race([job,new Promise(r=>setTimeout(()=>r('계속 그리는 중: build/'+P.name+'.done.json 을 기다린다'),90000))]);
