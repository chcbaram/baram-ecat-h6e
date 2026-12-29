// PCB 를 board.json 의 층 수(2 또는 4)로 하고 규칙을 JLCPCB(1 oz) 값으로 맞춘다. 이 PCB 의 규칙만 바꾼다
const PCB='{{PCB}}',S=ms=>new Promise(r=>setTimeout(r,ms));
const tab=await eda.dmt_EditorControl.openDocument(PCB);await eda.dmt_EditorControl.activateDocument(tab);await eda.dmt_EditorControl.waitForDocumentReady(tab,30000);await S(1500);
if((await eda.dmt_SelectControl.getCurrentDocumentInfo()).uuid!==PCB)return {abort:'PCB 가 활성 문서가 아님'};
const o={before:await eda.pcb_Layer.getTheNumberOfCopperLayers()};
if(o.before!=={{LAYERS}})o.setLayers=await eda.pcb_Layer.setTheNumberOfCopperLayers({{LAYERS}});await S(1000);
const cur=await eda.pcb_Drc.getCurrentRuleConfiguration(),c=cur.config,ph=c.Physics;o.rule=cur.name;
const sp=c.Spacing['Safe Spacing'].copperThickness1oz,T=sp.tables['1'].content,ix=n=>sp.row.indexOf(n);
const set=(a,b,v)=>{const i=ix(a),j=ix(b);if(i<0||j<0)throw new Error(a+'/'+b);T[Math.max(i,j)][Math.min(i,j)]=v};
sp.row.slice(0,-1).forEach(n=>set('Hole',n,0.2));
// 관통 패드: JLCPCB 는 패드 구멍에서 배선까지 최소 0.28(권장 0.35). 패드 테두리에 0.2 를 더해 지킨다
['Track','Via','Fill Region/Teardrop','Copper/Plane Zone'].forEach(n=>set('TH Pad',n,0.2));
set('Via','Copper/Plane Zone',0.2);   // 비아 둘레 구멍을 줄여 GND·전원 면이 덜 끊기게
c.Spacing['Other Spacing'].otherClearance.form.hole2Hole=0.45;
Object.assign(ph['Via Size'].viaSize.form,{viaOuterdiameterMin:0.45,viaInnerdiameterMin:0.2,viaOuterdiameterDefault:0.6,viaInnerdiameterDefault:0.3});
try{o.write=await eda.pcb_Drc.overwriteCurrentRuleConfiguration(c)}catch(e){o.write='ERR '+(e.message||e)}
await S(1000);const d=(await eda.pcb_Drc.getCurrentRuleConfiguration()).config;
o.after={layers:await eda.pcb_Layer.getTheNumberOfCopperLayers(),track:d.Physics.Track.copperThickness1oz.form.data['1'],via:d.Physics['Via Size'].viaSize.form};
o.save=await eda.pcb_Document.save();return o;
