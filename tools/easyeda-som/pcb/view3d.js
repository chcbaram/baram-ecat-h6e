// 3D 미리보기를 열어 비스듬히 본 그림(build/PCB_3D.png)과 위에서 본 그림(build/PCB_3D_top.png)을 저장한다
const S=ms=>new Promise(r=>setTimeout(r,ms)),T=(p,ms)=>Promise.race([p,new Promise((_,j)=>setTimeout(()=>j(new Error('timeout')),ms))]);
const PCB='{{PCB}}',B='{{BUILD}}',CX={{EX}}/.0254,CY=-{{EY}}/.0254,Z=Math.max({{EX}}/40,{{EY}}/24),o={},V=eda.pcb_3DPreview;
const t=await eda.dmt_EditorControl.openDocument(PCB),id='2d-'+t;o.tab=id;await eda.dmt_EditorControl.activateDocument(t);await S(2000);
o.d=await T(eda.dmt_EditorControl.openPcb3DPreview(),20000);await S(3000);try{await T(eda.dmt_EditorControl.activateDocument(id),8000)}catch(e){o.a=String(e.message||e)}await S(28000);
const shot=async f=>{const img=await T(eda.dmt_EditorControl.getCurrentRenderedAreaImage(id),15000);if(img)await eda.sys_FileSystem.saveFileToFileSystem(B+f,img,undefined,true);return img&&img.size};
let c;for(let k=0;k<3&&!c;k++){try{c=(await T(V.getCamera(),8000)).message}catch(e){o['e'+k]=String(e.message||e);try{await T(eda.dmt_EditorControl.activateDocument(id),5000)}catch(x){}}}if(!c)return o;
try{const i=JSON.parse(JSON.stringify(c));i.position={x:CX+3087.765*Z,y:CY-2680.276*Z,z:6474.127*Z};i.target={x:CX+31.5*Z,y:CY,z:137.3*Z};i.up={x:-.21976,y:.85595,z:.46803};i.scale=.72439;await T(V.setCamera(i),8000);await S(2500);o.iso=await shot('PCB_3D.png');
c.target={x:CX,y:CY,z:31.5};c.position={x:CX,y:CY-.62,z:8200*Z};c.up={x:0,y:1,z:0};c.scale=1;await T(V.setCamera(c),8000);await S(2500);o.top=await shot('PCB_3D_top.png')}catch(e){o.e9=String(e.message||e)}
const p=await eda.dmt_EditorControl.openDocument(PCB);await eda.dmt_EditorControl.activateDocument(p);return o;
