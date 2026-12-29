// SoM PCB 를 6층으로 하고 규칙을 JLCPCB 6층(1 oz) 값에 맞춘다. 이 PCB 의 규칙만 바꾼다. 괄호 안이 JLCPCB 최소값
const PCB='{{PCB}}',S=ms=>new Promise(r=>setTimeout(r,ms));
const tab=await eda.dmt_EditorControl.openDocument(PCB);await eda.dmt_EditorControl.activateDocument(tab);await eda.dmt_EditorControl.waitForDocumentReady(tab,30000);await S(1500);
if((await eda.dmt_SelectControl.getCurrentDocumentInfo()).uuid!==PCB)return {abort:'PCB 가 활성 문서가 아님'};
const o={before:await eda.pcb_Layer.getTheNumberOfCopperLayers()};
if(o.before!=={{LAYERS}})o.setLayers=await eda.pcb_Layer.setTheNumberOfCopperLayers({{LAYERS}});await S(1000);
const cur=await eda.pcb_Drc.getCurrentRuleConfiguration(),c=cur.config,ph=c.Physics;
const sp=c.Spacing['Safe Spacing'].copperThickness1oz,T=sp.tables['1'].content,ix=n=>sp.row.indexOf(n);
const set=(a,b,v)=>{const i=ix(a),j=ix(b);if(i<0||j<0)throw new Error(a+'/'+b);T[Math.max(i,j)][Math.min(i,j)]=v};
const CU=['Track','SMD Pad','TH Pad','SMD Test Point','TH Test Point','Via','Fill Region/Teardrop'];
for(const a of CU)for(const b of CU)set(a,b,0.12);                                  // 패드-선 0.12 (0.10)
set('Track','Track',0.102);set('Track','Via',0.102);set('Via','Via',0.102);         // 선-선, 선-비아, 비아-비아 0.102 (0.09, BGA 아래)
for(const b of CU)set('Copper/Plane Zone',b,0.2);set('Copper/Plane Zone','Copper/Plane Zone',0.2);
set('Copper/Plane Zone','Via',0.102);                                               // 내층 면이 BGA 비아 사이로 이어지게
for(const a of ['SMD Pad','SMD Test Point'])for(const b of ['SMD Pad','SMD Test Point'])set(a,b,0.15);   // 다른 넷 패드끼리 (0.15)
for(const b of CU)if(b!=='TH Pad')set('TH Pad',b,0.2);
sp.row.slice(0,-1).forEach(n=>set('Hole',n,0.2));                                   // 구멍-동박 0.2 (0.2)
[...CU,'Copper/Plane Zone'].forEach(n=>set('Board Outline',n,0.3));                 // 외곽-동박 0.3 (0.2)
c.Spacing['Other Spacing'].otherClearance.form.hole2Hole=0.2;                       // 비아 구멍끼리 (0.2). 부품 관통 패드는 없고 M2 구멍 4개는 멀다
Object.assign(ph.Track.copperThickness1oz.form.data['1'],{minValue:0.1,defaultValue:0.1});   // 선 폭 0.10 (0.09)
Object.assign(ph['Via Size'].viaSize.form,{viaOuterdiameterMin:0.45,viaInnerdiameterMin:0.2,viaOuterdiameterDefault:0.45,viaInnerdiameterDefault:0.2});   // 추가 비용이 없는 최소 비아
// 차동 페어: 적층 JLC06161H-3313, L1/L6, 바로 안쪽 GND. [폭, 간격, 길이차] mm. 페어별 규칙은 API 로 붙일 수 없어 DRC 는 기본값을 쓴다. 다섯 쌍 중 넷이 100M 이더넷이라 기본값을 4 로 둔다(USB 는 따로 잰다, 1.27 이하)
const DP={differentialPair:[0.12,0.18,4],ETH_100R:[0.12,0.18,4],USB_90R:[0.14,0.16,1.27]};
for(const [k,[w,g,t]] of Object.entries(DP))ph['Differential Pair'][k]={editName:k,unit:'mm',isSetDefault:k==='differentialPair',form:{strokeWidthTables:{status:1,data:{'1':{minValue:0.1,defaultValue:w,maxValue:2.54}}},diffPairSpacingTables:{status:1,data:{'1':{minValue:0.102,defaultValue:g,maxValue:0}}},toleranceUnit:'mm',differentailPairLenTolerMax:t}};
try{o.write=await eda.pcb_Drc.overwriteCurrentRuleConfiguration(c)}catch(e){o.write='ERR '+(e.message||e)}
await S(1000);
const have=(await eda.pcb_Drc.getAllDifferentialPairs()).map(d=>d.name);
for(const [n,p,q] of [['PHY0_TD','PHY0_TD_P','PHY0_TD_N'],['PHY0_RD','PHY0_RD_P','PHY0_RD_N'],['PHY1_TD','PHY1_TD_P','PHY1_TD_N'],['PHY1_RD','PHY1_RD_P','PHY1_RD_N'],['USB0_D','USB0_DP','USB0_DN']])if(!have.includes(n))await eda.pcb_Drc.createDifferentialPair(n,p,q);
await S(500);const d=(await eda.pcb_Drc.getCurrentRuleConfiguration()).config,q=d.Spacing['Safe Spacing'].copperThickness1oz.tables['1'].content;
o.after={layers:await eda.pcb_Layer.getTheNumberOfCopperLayers(),T:q.map(r=>r.map(v=>+v.toFixed(3)).join(' ')),track:d.Physics.Track.copperThickness1oz.form.data['1'],via:d.Physics['Via Size'].viaSize.form,other:d.Spacing['Other Spacing'].otherClearance.form,dp:Object.keys(d.Physics['Differential Pair']),pairs:(await eda.pcb_Drc.getAllDifferentialPairs()).map(p=>p.name)};
o.save=await eda.pcb_Document.save();return o;
