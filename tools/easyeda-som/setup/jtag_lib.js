// 아랫면 JTAG 패드(1.27 mm 2x5)를 부품으로 만든다. 프로젝트 라이브러리에 풋프린트와 디바이스를 넣는다. 이미 있으면 풋프린트만 새로 그린다. 저장은 부품을 회로도에 놓을 때 된다
// 풋프린트는 부품이 놓이는 면에서 본 모양(홀수 왼쪽, 1번 위)이고 아랫면에 놓는다. 1·2번은 도금 구멍, 3~10번은 패드. 테스트 패드라 솔더 페이스트가 없고 BOM 에서 뺀다
// EasyEDA 4.1.140: 프로젝트 라이브러리에서는 심볼을 고칠 수 없다. 시스템의 2x5 헤더(C9900017137) 심볼을 회로도에 한 번 놓아 가져온 것을 쓴다. 풋프린트는 footprintUuid 로만 연결된다
const P='project',N='JTAG_PAD_2x5_P1.27',PG='{{PAGE_CONN}}',o={},S=ms=>new Promise(r=>setTimeout(r,ms)),m=v=>v/.0254;
const find=async(L,n)=>((await L.search(n,P)).find(x=>x.name===n)||{}).uuid,ready=async(t,u)=>{await eda.dmt_EditorControl.activateDocument(t);if(!await eda.dmt_EditorControl.waitForDocumentReady(t,20000)||(await eda.dmt_SelectControl.getCurrentDocumentInfo()).uuid!==u)throw new Error('문서를 열지 못함');await S(800)};
const fp=o.fp=await find(eda.lib_Footprint,N)||await eda.lib_Footprint.create(P,N,[],'JTAG 패드 1.27 mm 2x5, 1·2번 도금 구멍'),t=await eda.lib_Footprint.openInEditor(fp,P);await ready(t,fp);
const A=eda.pcb_PrimitivePad,old=await A.getAllPrimitiveId();if(old.length)await A.delete(old);
for(let n=1;n<=10;n++){const h=n<3,d=m(h?1:.8);await A.create(h?12:1,String(n),m(n%2?-.635:.635),m((2-(n-1>>1))*1.27),0,['ELLIPSE',d,d],'',h?['ROUND',m(.6)]:null,0,0,0,h,1)}
o.pads=(await A.getAll()).length;await eda.pcb_Document.save();await S(800);await eda.dmt_EditorControl.closeDocument(t);
await ready(await eda.dmt_EditorControl.openDocument(PG),PG);const h=(await eda.lib_Device.getByLcscIds(['C9900017137']))[0];let sy=await find(eda.lib_Symbol,'1.27_2X5_2.0THR');
if(!sy){const c=await eda.sch_PrimitiveComponent.create(h,1500,100,undefined,0,false,false,false);sy=c.getState_Symbol().uuid;await eda.sch_PrimitiveComponent.delete([c.getState_PrimitiveId()])}
const dv=o.dev=await find(eda.lib_Device,N)||await eda.lib_Device.create(P,N,[],{symbolType:2});
o.link=await eda.lib_Device.modify(dv,P,undefined,undefined,{symbolUuid:sy,footprintUuid:fp});o.prop=await eda.lib_Device.modify(dv,P,undefined,undefined,undefined,undefined,{designator:'J?',addIntoBom:false,addIntoPcb:true});return o;
