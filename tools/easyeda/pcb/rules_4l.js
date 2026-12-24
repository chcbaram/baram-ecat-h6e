// PCB 를 4층으로 하고 DRC 규칙을 'JLCPCB 다층(1 oz)' 값에서 이 보드에 맞게 고쳐 넣는다. 이 PCB 의 규칙만 바꾸고 EasyEDA 규칙 목록은 건드리지 않는다.
const PCB='9998d4808fec54c5',S=ms=>new Promise(r=>setTimeout(r,ms));
const tab=await eda.dmt_EditorControl.openDocument(PCB);await eda.dmt_EditorControl.activateDocument(tab);await S(1000);
if((await eda.dmt_SelectControl.getCurrentDocumentInfo()).uuid!==PCB)return {abort:'PCB 가 활성 문서가 아님'};
const o={before:await eda.pcb_Layer.getTheNumberOfCopperLayers()};
if(o.before!==4)o.setLayers=await eda.pcb_Layer.setTheNumberOfCopperLayers(4);await S(1000);
const cur=await eda.pcb_Drc.getCurrentRuleConfiguration(),c=cur.config,ph=c.Physics;
const sp=c.Spacing['Safe Spacing'].copperThickness1oz,T=sp.tables['1'].content,ix=n=>sp.row.indexOf(n);
const set=(a,b,v)=>{const i=ix(a),j=ix(b);if(i<0||j<0)throw new Error(a+'/'+b);T[Math.max(i,j)][Math.min(i,j)]=v};
set('Via','Track',0.102);                      // JLC 패드-선 0.1. 0.8 피치 BGA 의 0.45 비아 사이로 0.1 선 1개
set('Copper/Plane Zone','Via',0.102);          // BGA 아래 내층 면이 비아 사이에서 이어지게(폭 0.146)
sp.row.slice(0,-1).forEach(n=>set('Hole',n,0.2));   // JLC 비아 구멍-동박 0.2 (프리셋 0.176)
c.Spacing['Other Spacing'].otherClearance.form.hole2Hole=0.45;                   // JLC 관통 패드 구멍끼리 0.45 (프리셋 0.3)
ph.Track.copperThickness1oz.form.data['1'].minValue=0.102;                       // JLC 다층 0.09
Object.assign(ph['Via Size'].viaSize.form,{viaOuterdiameterMin:0.45,viaInnerdiameterMin:0.2,viaOuterdiameterDefault:0.45,viaInnerdiameterDefault:0.2});   // 추가 비용이 없는 최소 비아
try{o.write=await eda.pcb_Drc.overwriteCurrentRuleConfiguration(cur.config)}catch(e){o.write='ERR '+(e.message||e)}
await S(1000);const r=await eda.pcb_Drc.getCurrentRuleConfiguration(),d=r.config,q=d.Spacing['Safe Spacing'].copperThickness1oz.tables['1'].content;
o.after={name:r.name,layers:await eda.pcb_Layer.getTheNumberOfCopperLayers(),inner:(await eda.pcb_Layer.getAllLayers()).filter(l=>l.id>=15&&l.id<=17).map(l=>[l.name,l.type,l.layerStatus]),viaTrack:q[ix('Via')][0],zoneVia:q[ix('Copper/Plane Zone')][ix('Via')],hole:q[ix('Hole')],h2h:d.Spacing['Other Spacing'].otherClearance.form.hole2Hole,track:d.Physics.Track.copperThickness1oz.form.data['1'],via:d.Physics['Via Size'].viaSize.form};
o.save=await eda.pcb_Document.save();return o;
