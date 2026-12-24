// 생산 파일 원본을 build/prod/ 에 저장한다(읽기만 한다). 그다음 python3 pcb/production.py build/prod
const cur=await eda.dmt_SelectControl.getCurrentDocumentInfo();if(cur.uuid!=='9998d4808fec54c5')return {abort:cur};
const D='/Users/hancheol/hdd/git/baram-ecat-h6e/tools/easyeda/build/prod/',M=eda.pcb_ManufactureData,o={};
const W=async(n,x)=>{if(!x)throw new Error(n+' 없음');o[n]=[x.size,await eda.sys_FileSystem.saveFileToFileSystem(D+n,x)]};
const F={integerNumber:4,decimalNumber:5},DR={metallicDrillingInformation:true,nonMetallicDrillingInformation:true,drillTable:true,flyingProbeTestingFile:false};
await W('gerber.zip',await M.getGerberFile('Gerber',false,'mm',F,DR));
await W('pads.zip',await M.getGerberFile('pads',false,'mm',F,DR,undefined,['Pad','BoardOutline']));   // 비아를 뺀 드릴(부품 구멍만)
await W('bom.csv',await M.getBomFile('BOM','csv'));await W('pos.csv',await M.getPickAndPlaceFile('POS','csv','mm'));
return o;
