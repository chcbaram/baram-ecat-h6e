// PCB 문서를 만들고 보드에 넣는다(한 번만 실행). 돌려준 uuid(pcb.uuid)를 ids.json 의 pcb 에 적는다
const o={},S=ms=>new Promise(r=>setTimeout(r,ms));let g;for(let i=0;i<20&&!g;i++){await eda.dmt_Project.waitForReady();g=await eda.dmt_Schematic.getAllSchematicPagesInfo();if(!g)await S(1000)}   // 막 연 프로젝트는 잠시 비어 있다
if(!g)return {abort:'회로도를 읽지 못함'};o.pages=g.map(p=>[p.name,p.uuid]);
const have=((await eda.dmt_Pcb.getAllPcbsInfo())||[]).filter(p=>p.name==='{{PCBN}}');if(have.length)return {already:have};   // 기존 보드의 PCB 는 그대로 둔다
const bs=await eda.dmt_Board.getAllBoardsInfo();const me=bs.find(b=>b.name==='{{BOARD}}');if(me&&me.pcb)return {abort:'이미 PCB 가 이어져 있음',me};if(!me)return {abort:'보드 {{BOARD}} 가 없음',boards:bs.map(b=>b.name)};
const id=await eda.dmt_Pcb.createPcb('{{BOARD}}');if(!id)return {abort:'PCB 를 만들지 못함'};await eda.dmt_Project.waitForReady();await S(2000);
o.rename=await eda.dmt_Pcb.modifyPcbName(id,'{{PCBN}}');await eda.dmt_Project.waitForReady();await S(1500);
o.pcb=await eda.dmt_Pcb.getPcbInfo(id);o.boards=(await eda.dmt_Board.getAllBoardsInfo()).map(b=>[b.name,b.schematic&&b.schematic.name,b.pcb&&b.pcb.name]);return JSON.parse(JSON.stringify(o,(k,v)=>k==='data'?undefined:v));
