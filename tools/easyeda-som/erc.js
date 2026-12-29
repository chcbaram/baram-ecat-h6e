// 회로도 DRC. 결과 요약을 돌려준다
const r=await eda.sch_Drc.check(true,false,true);return JSON.parse(JSON.stringify(r,(k,v)=>v===undefined?null:v));
