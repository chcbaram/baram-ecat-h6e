// pcb/place.py 가 데이터를 채워 build/pcb_apply.js 를 만든다. 잠긴 부품과 사용자가 옮긴 부품은 두고, 자리가 바뀐 부품만 옮긴다.
const D=/*DATA*/;const OLD=/*OLD*/;const LOGO=/*LOGO*/;const OUT='/*OUT*/';
const S=ms=>new Promise(r=>setTimeout(r,ms));const PCB='{{PCB}}';const err=[];
let tab;for(let i=0;i<20&&!tab;i++){try{tab=await eda.dmt_EditorControl.openDocument(PCB)}catch(e){}if(!tab)await S(1000)}
await eda.dmt_EditorControl.activateDocument(tab);const rdy=await eda.dmt_EditorControl.waitForDocumentReady(tab,30000);await S(1000);
const cur=await eda.dmt_SelectControl.getCurrentDocumentInfo();if(!rdy||cur.uuid!==PCB)return {abort:cur};
const cs=await eda.pcb_PrimitiveComponent.getAll();const locked=[],moved=[],userMoved=[];
for(const c of cs){const r=c.getState_Designator(),t=D.parts[r];if(!t){err.push('좌표 없음 '+r);continue}
  if(c.getState_PrimitiveLock()){locked.push(r);continue}
  // 마지막으로 적용한 자리와 다른 곳(보드 안)에 있으면 사용자가 옮긴 것: 그대로 둔다. 보드 밖은 새로 가져온 부품
  const x=c.getState_X(),y=c.getState_Y(),o=(OLD.parts||{})[r],at=q=>q&&c.getState_Layer()===(q.layer||1)&&Math.abs(q.x-x)<1&&Math.abs(q.y-y)<1&&Math.round(q.rot-c.getState_Rotation())%360===0;
  if(at(t))continue;if(o&&!at(o)&&x>=0&&x<=D.outline[0]&&y<=0&&y>=-D.outline[1]){userMoved.push(r);continue}
  try{await eda.pcb_PrimitiveComponent.modify(c.getState_PrimitiveId(),{layer:t.layer||1,x:t.x,y:t.y,rotation:t.rot});moved.push(r)}catch(e){err.push(r+' '+(e.message||e))}}
// 실크·구멍·외곽: 마지막 적용값(OLD)과 설계(D)를 비교해 바뀐 항목만 지우고 만든다.
// 설계는 그대로인데 보드에 없는 것은 사용자가 옮기거나 지운 것이므로 다시 만들지 않고 userSilk 로 알린다.
const near=(a,b,t=1.5)=>Math.abs(a-b)<t,deg=(a,b)=>Math.round(a-b)%360===0;const silk={},userSilk=[];
const poly=a=>eda.pcb_MathPolygon.createPolygon(a);const num=q=>q.filter(a=>typeof a==='number');
const sync=async(k,board,eq,old,want,del,make,name)=>{const st=silk[k]={keep:0,del:0,add:0},free=[...board],left=[...old],add=[];
  const take=d=>{const i=free.findIndex(p=>eq(p,d));return i<0?null:free.splice(i,1)[0]};
  for(const d of want){const i=left.findIndex(o=>JSON.stringify(o)===JSON.stringify(d));if(i>=0)left.splice(i,1);if(take(d))st.keep++;else if(i>=0)userSilk.push(name(d));else add.push(d)}
  for(const o of left){const p=take(o);if(p){await del(p.getState_PrimitiveId());st.del++}else userSilk.push(name(o))}
  for(const d of add){try{if(await make(d))st.add++;else err.push('생성 실패 '+name(d))}catch(e){err.push(name(d)+' '+(e.message||e))}}
  if(free.length)st.other=free.length};
const pl=await eda.pcb_PrimitivePolyline.getAll(),src=p=>p.getState_Polygon().getSource(),PL=eda.pcb_PrimitivePolyline,dl=id=>PL.delete(id);
await sync('outline',pl.filter(p=>p.getState_Layer()===11),(p,o)=>{const q=src(p);return q[0]==='R'&&near(q[3],o[0])&&near(q[4],o[1])&&near(q[6]||0,o[2])},OLD.outline?[OLD.outline]:[],[D.outline],dl,o=>PL.create('',11,poly(['R',0,0,o[0],o[1],0,o[2]]),10,true),()=>'외곽');
const sl=pl.filter(p=>[3,4].includes(p.getState_Layer()));
await sync('box',sl.filter(p=>src(p)[0]==='R'),(p,b)=>{const q=src(p);return p.getState_Layer()===b[4]&&[0,1,2,3].every(i=>near(q[i+1],b[i]))},OLD.boxes||[],D.boxes,dl,b=>PL.create('',b[4],poly(['R',b[0],b[1],b[2],b[3],0,b[5]||0]),10,false),b=>'표 '+b);
await sync('line',sl.filter(p=>src(p)[0]!=='R'),(p,l)=>{const v=num(src(p));const has=(a,b)=>{for(let i=0;i<b.length;i+=2){let k=0;for(let j=0;j<a.length;j+=2)if(near(a[j],b[i])&&near(a[j+1],b[i+1]))k=1;if(!k)return false}return true};return p.getState_Layer()===l[2]&&has(v,l[0])&&has(l[0],v)},OLD.lines||[],D.lines,dl,l=>PL.create('',l[2],poly([l[0][0],l[0][1],'L',...l[0].slice(2)]),l[1],false),l=>'선 '+l[0].slice(0,4));
await sync('hole',(await eda.pcb_PrimitivePad.getAll()).filter(p=>p.getState_Hole()&&!p.getState_Net()&&p.getState_PadNumber()==='1'),(p,h)=>near(h[0],p.getState_X())&&near(h[1],p.getState_Y()),OLD.holes||[],D.holes,id=>eda.pcb_PrimitivePad.delete(id),h=>eda.pcb_PrimitivePad.create(12,'1',h[0],h[1],0,['ELLIPSE',D.hole[1],D.hole[1]],'',['ROUND',D.hole[0]],0,0,0,true,0,undefined,null,undefined,true),h=>'구멍 '+h);
// 바텀 레이어 글자는 EasyEDA 가 자동으로 뒤집으므로 mirror 는 항상 false
await sync('text',await eda.pcb_PrimitiveString.getAll(),(p,t)=>p.getState_Text()===t.s&&p.getState_Layer()===t.layer&&near(p.getState_X(),t.x)&&near(p.getState_Y(),t.y)&&near(p.getState_FontSize(),t.size,.5)&&near(p.getState_LineWidth(),t.lw,.5)&&deg(p.getState_Rotation(),t.rot),
  OLD.texts||[],D.texts,id=>eda.pcb_PrimitiveString.delete(id),t=>eda.pcb_PrimitiveString.create(t.layer,t.x,t.y,t.s,'default2',t.size,t.lw,5,t.rot,false,0,false,false),t=>`${t.s} (L${t.layer} ${(t.x*.0254).toFixed(2)}, ${(-t.y*.0254).toFixed(2)})`);
// 로고 [x,y,w,h,rot]: 이미지의 왼쪽 위 모서리 기준. 아랫면은 EasyEDA 가 알아서 뒤집으므로(기준점은 오른쪽 위) 반전하지 않는다
await sync('logo',(await eda.pcb_PrimitiveImage.getAll()).filter(p=>[3,4].includes(p.getState_Layer())),(p,l)=>p.getState_Layer()===l[5]&&near(p.getState_X(),l[0])&&near(p.getState_Y(),l[1])&&near(p.getState_Width(),l[2])&&near(p.getState_Height(),l[3])&&deg(p.getState_Rotation(),l[4]),
  OLD.logo?[OLD.logo]:[],D.logo?[D.logo]:[],id=>eda.pcb_PrimitiveImage.delete(id),l=>eda.pcb_PrimitiveImage.create(l[0],l[1],eda.pcb_MathPolygon.createComplexPolygon(LOGO),l[5],l[2],l[3],l[4],false,false),()=>'로고');
// 아랫면 실크 그림(backsilk.py) [x,y,가로,세로,회전,층,이름,윤곽]. 자리가 같고 내용만 바뀐 것은 먼저 지운다. 아랫면은 EasyEDA 가 뒤집으므로 반전하지 않는다(기준점은 오른쪽 위)
const im=async()=>(await eda.pcb_PrimitiveImage.getAll()).filter(p=>p.getState_Layer()===4),ieq=(p,l)=>near(p.getState_X(),l[0])&&near(p.getState_Y(),l[1])&&near(p.getState_Width(),l[2])&&near(p.getState_Height(),l[3])&&deg(p.getState_Rotation(),l[4]);
if(OLD.images){const w=(D.images||[]).map(d=>JSON.stringify(d));for(const o of OLD.images)if(!w.includes(JSON.stringify(o))){const p=(await im()).find(p=>ieq(p,o));if(p)await eda.pcb_PrimitiveImage.delete(p.getState_PrimitiveId())}OLD.images=OLD.images.filter(o=>w.includes(JSON.stringify(o)))}
await sync('image',await im(),ieq,OLD.images||[],D.images||[],id=>eda.pcb_PrimitiveImage.delete(id),l=>eda.pcb_PrimitiveImage.create(l[0],l[1],eda.pcb_MathPolygon.createComplexPolygon(l[7]),l[5],l[2],l[3],l[4],false,false),l=>'그림 '+l[6]);
// 아랫면 JTAG 패드 [번호,x,y,지름,넷,구멍]. 구멍이 있으면 도금 관통
// 부품에 딸리지 않은 JTAG 패드(예전 방식). 지금은 J3 부품이라 D.jpads 가 비어 있고, 남아 있으면 지운다
const own=new Set();for(const c of await eda.pcb_PrimitiveComponent.getAll())for(const p of await c.getAllPins())own.add(p.getState_PrimitiveId());
await sync('jpad',(await eda.pcb_PrimitivePad.getAll()).filter(p=>!own.has(p.getState_PrimitiveId())).filter(p=>p.getState_Layer()===2&&!p.getState_Hole()||p.getState_Layer()===12&&p.getState_Hole()&&p.getState_Net()),(p,q)=>p.getState_PadNumber()===q[0]&&near(p.getState_X(),q[1])&&near(p.getState_Y(),q[2])&&p.getState_Net()===q[4]&&!!p.getState_Hole()===!!q[5],OLD.jpads||[],D.jpads,id=>eda.pcb_PrimitivePad.delete(id),q=>q[5]?eda.pcb_PrimitivePad.create(12,q[0],q[1],q[2],0,['ELLIPSE',q[3],q[3]],q[4],['ROUND',q[5]],0,0,0,true,1):eda.pcb_PrimitivePad.create(2,q[0],q[1],q[2],0,['ELLIPSE',q[3],q[3]],q[4],null,0,0,0,false,1),q=>'JTAG 패드 '+q[0]);
let hid=0;for(const a of await eda.pcb_PrimitiveAttribute.getAll())if(a.getState_ValueVisible()||a.getState_KeyVisible()){await eda.pcb_PrimitiveAttribute.modify(a.getState_PrimitiveId(),{keyVisible:false,valueVisible:false});hid++}
await S(1000);await eda.pcb_Document.save();await S(1000);
const real={};for(const c of await eda.pcb_PrimitiveComponent.getAll())real[c.getState_Designator()]={id:c.getState_PrimitiveId(),x:c.getState_X(),y:c.getState_Y(),rot:c.getState_Rotation(),lock:c.getState_PrimitiveLock(),pads:(await c.getAllPins()).map(p=>[p.getState_PadNumber(),p.getState_X(),p.getState_Y(),p.getState_Net()])};
const W8=(n,o)=>eda.sys_FileSystem.saveFileToFileSystem(OUT+'/'+n,new Blob([typeof o==='string'?o:JSON.stringify(o)]));
await W8('pcb_applied.json',D);await W8('pcb_real.json',real);
let shot='ok';try{await eda.pcb_Document.zoomToBoardOutline();await S(2500);await eda.sys_FileSystem.saveFileToFileSystem(OUT+'/PCB.png',await eda.dmt_EditorControl.getCurrentRenderedAreaImage(tab))}catch(e){shot='화면 저장 실패: '+(e.message||e)}   // 배치와는 무관
return {err,moved,locked,userMoved,hid,silk,userSilk,shot};
