// 생산 파일 원본을 build/prod/ 에 저장한다(읽기만 한다). 그다음 python3 pcb/production.py
const PCB='{{PCB}}',D='{{BUILD}}prod/',M=eda.pcb_ManufactureData,o={};const tab=await eda.dmt_EditorControl.openDocument(PCB);await eda.dmt_EditorControl.activateDocument(tab);await eda.dmt_EditorControl.waitForDocumentReady(tab,30000);await new Promise(r=>setTimeout(r,1000));
if((await eda.dmt_SelectControl.getCurrentDocumentInfo()).uuid!==PCB)return {abort:'PCB 가 활성 문서가 아님'};
const W=async(n,x)=>{if(!x)throw new Error(n+' 없음');o[n]=[x.size,await eda.sys_FileSystem.saveFileToFileSystem(D+n,x,undefined,true)]};
const F={integerNumber:4,decimalNumber:5},DR={metallicDrillingInformation:true,nonMetallicDrillingInformation:true,drillTable:true,flyingProbeTestingFile:false};
await W('gerber.zip',await M.getGerberFile('Gerber',false,'mm',F,DR));
await W('pads.zip',await M.getGerberFile('pads',false,'mm',F,DR,undefined,['Pad','BoardOutline']));   // 비아를 뺀 드릴(JTAG 구멍과 M2 구멍만)
await W('bom.csv',await M.getBomFile('BOM','csv'));await W('pos.csv',await M.getPickAndPlaceFile('POS','csv','mm'));
return o;
