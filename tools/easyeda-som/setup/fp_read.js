// 풋프린트의 패드 위치(mm, 부품 원점 기준)를 읽는다. PCB 에 잠깐 놓았다가 지운다. python3 js.py setup/fp_read.js 'IDS=["C165948"]'
const IDS={{IDS}},PCB='{{PCB}}',S=ms=>new Promise(r=>setTimeout(r,ms)),out={},err=[];
let t;for(let i=0;i<20&&!t;i++){try{t=await eda.dmt_EditorControl.openDocument(PCB)}catch(e){}if(!t)await S(800)}await eda.dmt_EditorControl.activateDocument(t);await S(1500);
if((await eda.dmt_SelectControl.getCurrentDocumentInfo()).uuid!==PCB)return {abort:1};
for(const id of IDS){try{const d=await eda.lib_Device.getByLcscIds([id]);const c=await eda.pcb_PrimitiveComponent.create(d[0],1,0,0,0,false);if(!c){err.push('실패 '+id);continue}
 const f=v=>Math.round(v*.0254*100)/100;const bb=await eda.pcb_Primitive.getPrimitivesBBox([c.getState_PrimitiveId()]);
 out[id]={name:d[0].name,bb:bb&&[f(bb.minX),f(bb.minY),f(bb.maxX),f(bb.maxY)],pads:(await c.getAllPins()).map(p=>[p.getState_PadNumber(),f(p.getState_X()),f(p.getState_Y()),JSON.stringify(p.getState_Pad()),p.getState_Rotation()].join(' '))};
 await eda.pcb_PrimitiveComponent.delete([c.getState_PrimitiveId()])}catch(e){err.push(id+' '+(e.message||e))}}
return {out,err};
