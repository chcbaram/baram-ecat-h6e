// PCB DRC 실행 결과를 build/drc.json 으로 저장 (pcb/drc.py 가 요약)
const r=await eda.pcb_Drc.check(true,false,true);
await eda.sys_FileSystem.saveFileToFileSystem('/Users/hancheol/hdd/git/baram-ecat-h6e/tools/easyeda/build/drc.json',new Blob([JSON.stringify(r)]));
return r.map(g=>[g.name,g.count]);
