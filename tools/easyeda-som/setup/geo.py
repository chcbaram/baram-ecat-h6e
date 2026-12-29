"""쓸 부품(LCSC 번호)의 심볼 핀 좌표를 읽는 스크립트를 만든다: python3 setup/geo.py C123 ... -> build/geo_read.js (invoke) -> python3 setup/geo.py merge
마지막 페이지에 잠깐 놓았다가 지운다. 결과는 geo.json 에 합친다."""
import json,os,sys
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import board as K
B=K.H; G=B+'/geo.json'; g=json.load(open(G)) if os.path.exists(G) else {}
if sys.argv[1]=='merge':
    n=json.load(open(B+'/build/geo_new.json'))
    for k,v in n.items(): g[k]=v['pins']; print(k,v['name'],v['fp'],v['pins'] if len(v['pins'])<25 else len(v['pins']))
    json.dump(g,open(G,'w'),ensure_ascii=False)
else:
    ids=[i for i in sys.argv[1:] if i not in g]; U=K.IDS['pages'][K.PAGES[-1]]
    open(B+'/build/geo_read.js','w').write('''const IDS=%s,U='%s',S=ms=>new Promise(r=>setTimeout(r,ms)),out={},err=[];
let t;for(let i=0;i<20&&!t;i++){try{t=await eda.dmt_EditorControl.openDocument(U)}catch(e){}if(!t)await S(800)}await eda.dmt_EditorControl.activateDocument(t);await eda.dmt_EditorControl.waitForDocumentReady(t,30000);await S(1200);
if((await eda.dmt_SelectControl.getCurrentDocumentInfo()).uuid!==U)return {abort:1};
const T0=Date.now();for(const id of IDS){if(Date.now()-T0>70000){err.push('시간 초과, 남은 것 '+id);break}try{const d=await eda.lib_Device.getByLcscIds([id]);if(!d||!d[0]){err.push('없음 '+id);continue}
 const c=await eda.sch_PrimitiveComponent.create(d[0],800,600,undefined,0,false,true,true);if(!c){err.push('만들지 못함 '+id);continue}
 out[id]={name:d[0].name,fp:(c.getState_Footprint()||{}).name,pins:(await c.getAllPins()).map(p=>[p.getState_PinNumber(),p.getState_PinName(),Math.round((p.getState_X()-800)*100)/100,Math.round((p.getState_Y()-600)*100)/100])};
 await eda.sch_PrimitiveComponent.delete([c.getState_PrimitiveId()])}catch(e){err.push(id+' '+(e.message||e))}}
await eda.sch_Document.save();
await eda.sys_FileSystem.saveFileToFileSystem('%s/build/geo_new.json',new Blob([JSON.stringify(out)]),undefined,true);return {n:Object.keys(out).length,err};
'''%(json.dumps(ids),U,B)); print(len(ids))
