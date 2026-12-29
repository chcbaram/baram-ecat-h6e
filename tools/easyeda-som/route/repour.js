// 이미 있는 면을 다시 채우고(pcb/fine.py 다음) 결과를 build/poured.json 으로 저장한다
const PCB='{{PCB}}',o={};const tab=await eda.dmt_EditorControl.openDocument(PCB);await eda.dmt_EditorControl.activateDocument(tab);await eda.dmt_EditorControl.waitForDocumentReady(tab,30000);await new Promise(r=>setTimeout(r,1000));
if((await eda.dmt_SelectControl.getCurrentDocumentInfo()).uuid!==PCB)return {abort:'PCB 가 활성 문서가 아님'};
o.re=(await eda.pcb_PrimitivePour.rebuildAllCopperRegions()).length;const PD=(await eda.pcb_PrimitivePoured.getAll()).map(p=>({pour:p.getState_PourPrimitiveId(),fills:p.getState_PourFills().map(x=>({id:x.id,fill:x.fill,lw:x.lineWidth,path:x.path?.getSource?.()??x.path}))}));
const pp=(await eda.pcb_PrimitivePour.getAll()).map(p=>[p.getState_PrimitiveId(),p.getState_PourName(),p.getState_Layer(),p.getState_Net(),p.getState_LineWidth(),p.getState_PourPriority()]);
await eda.sys_FileSystem.saveFileToFileSystem('{{BUILD}}poured.json',new Blob([JSON.stringify({pp,out:PD})]),undefined,true);o.fills=pp.map(p=>[p[1],p[4],PD.find(x=>x.pour===p[0])?.fills.length]);o.save=await eda.pcb_Document.save();return o;
