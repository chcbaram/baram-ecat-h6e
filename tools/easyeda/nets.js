// EasyEDA 가 추출한 넷리스트를 build/easyeda.net 으로 저장 (invoke codeFile 로 실행)
const nl=await eda.sch_Netlist.getNetlist('Protel2');
await eda.sys_FileSystem.saveFileToFileSystem('/Users/hancheol/hdd/git/baram-ecat-h6e/tools/easyeda/build/easyeda.net',new Blob([nl]));
return nl.length;
