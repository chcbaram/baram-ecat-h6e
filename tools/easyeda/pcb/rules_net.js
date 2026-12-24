// 넷별 선폭과 차동 페어. rules_4l.js 다음에 실행한다.
const PCB='9998d4808fec54c5',S=ms=>new Promise(r=>setTimeout(r,ms));
const tab=await eda.dmt_EditorControl.openDocument(PCB);await eda.dmt_EditorControl.activateDocument(tab);await S(1000);
if((await eda.dmt_SelectControl.getCurrentDocumentInfo()).uuid!==PCB)return {abort:'PCB 가 활성 문서가 아님'};
const o={};const cur=await eda.pcb_Drc.getCurrentRuleConfiguration(),c=cur.config,T=c.Physics.Track;
const W={PWR_5V:[0.2,0.8],PWR_3V3:[0.127,0.5],PWR_AUX:[0.127,0.3],VBUS_USB0:[0.127,0.8]};   // [최소, 기본] mm. 최소는 볼·핀에 붙는 짧은 구간용. USB0_VBUS 는 MCU 전압 감지 볼까지 가는 0.127 선이 있다(전류는 커넥터–PTC 사이만)
for(const [k,[a,b]] of Object.entries(W))T[k]={editName:k,unit:'mm',isSetDefault:false,form:{status:1,data:{'1':{minValue:a,defaultValue:b,maxValue:10}}}};
// 차동 페어: [폭 최소, 기본, 간격 최소, 기본, P/N 길이차] mm. 7628 4층, 바로 아래 GND. API 로는 페어마다 규칙을 고를 수 없어
// 기본 규칙을 USB HS 기준(1.27 mm)으로 두고, ETH_100R(4 mm)·USB_90R 은 규칙 창에서 직접 고를 수 있게 넣어만 둔다
const D={differentialPair:[0.127,0.2,0.15,0.2,1.27],ETH_100R:[0.127,0.2,0.152,0.2,4],USB_90R:[0.127,0.24,0.15,0.16,1.27]};
for(const [k,[a,b,g,h,t]] of Object.entries(D))c.Physics['Differential Pair'][k]={editName:k,unit:'mm',isSetDefault:k==='differentialPair',form:{strokeWidthTables:{status:1,data:{'1':{minValue:a,defaultValue:b,maxValue:2.54}}},diffPairSpacingTables:{status:1,data:{'1':{minValue:g,defaultValue:h,maxValue:0}}},toleranceUnit:'mm',differentailPairLenTolerMax:t}};
o.write=await eda.pcb_Drc.overwriteCurrentRuleConfiguration(c);await S(800);
// 이름 없는 전원 넷($...)은 부품 핀으로 찾는다
const pin={};for(const p of await eda.pcb_PrimitiveComponent.getAll()){const r=p.getState_Designator();if(['F1','F2','L2','L3'].includes(r))for(const q of await p.getAllPins())pin[r+'.'+q.getState_PadNumber()]=q.getState_Net()}
const M={VBUS_USB0:['USB0_VBUS'],PWR_5V:['+5V','DBG_VBUS',pin['F1.2'],pin['F2.2'],pin['L3.1']],PWR_3V3:['+3V3','VDD_SOC',pin['L2.1']],PWR_AUX:['+3V3A','VDD_PHY0CAP','VDD_PHY1CAP','VDD_OTPCAP','VDD_PMCCAP']};o.map=M;
const nr=await eda.pcb_Drc.getNetRules();for(const n of nr)for(const [k,l] of Object.entries(M))if(l.includes(n.name))n.Track=k;
o.nr=await eda.pcb_Drc.overwriteNetRules(nr);await S(500);
const have=(await eda.pcb_Drc.getAllDifferentialPairs()).map(d=>d.name);
for(const [n,p,q] of [['PHY0_TD','PHY0_TD_P','PHY0_TD_N'],['PHY0_RD','PHY0_RD_P','PHY0_RD_N'],['PHY1_TD','PHY1_TD_P','PHY1_TD_N'],['PHY1_RD','PHY1_RD_P','PHY1_RD_N'],['USB0_D','USB0_DP','USB0_DN'],['DBG_D','DBG_DP','DBG_DN']])if(!have.includes(n))await eda.pcb_Drc.createDifferentialPair(n,p,q);
await S(500);o.after=(await eda.pcb_Drc.getNetRules()).filter(n=>n.Track!=='default').map(n=>n.name+' '+n.Track);o.dp=await eda.pcb_Drc.getAllDifferentialPairs();
const r=(await eda.pcb_Drc.getCurrentRuleConfiguration()).config;o.tracks=Object.entries(r.Physics.Track).map(([k,v])=>[k,v.isSetDefault,JSON.stringify(v.form.data)]);o.dpr=Object.entries(r.Physics['Differential Pair']).map(([k,v])=>[k,v.form.differentailPairLenTolerMax]);
o.via=r.Physics['Via Size'].viaSize.form.viaOuterdiameterMin;o.layers=await eda.pcb_Layer.getTheNumberOfCopperLayers();o.save=await eda.pcb_Document.save();return o;
