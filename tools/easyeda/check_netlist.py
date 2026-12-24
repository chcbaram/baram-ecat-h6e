"""EasyEDA 넷리스트(build/easyeda.net) <-> 설계(build/netlist.json) <-> 핸드오프 6장 대조"""
import re,json
from sch import OUT
from doc6 import SIG,BALL,SPARE
t=open(OUT+'/easyeda.net',encoding='utf-8-sig').read().replace('\r','')
E={}
for m in re.finditer(r'^\(\n(.*?)\n\)',t,re.S|re.M):
    L=m[1].split('\n'); E[L[0].strip()]={re.match(r'(\S+?)-(\S+)',x)[0].replace('-','.',1) for x in L[1:] if x.strip()}
D={k:set(v) for k,v in json.load(open(OUT+'/netlist.json')).items()}
D={k:v for k,v in D.items() if len(v)>1 or not k.startswith('$')}; E={k:v for k,v in E.items() if len(v)>1 or not k.startswith('$')}
bad=0
sd={frozenset(v):k for k,v in D.items()}; se={frozenset(v):k for k,v in E.items()}
for s,k in sd.items():
    if s not in se: bad+=1; print('설계에만',k,sorted(s-E.get(k,set())),'<>',sorted(E.get(k,set())-s))
    elif not k.startswith('$') and se[s]!=k: bad+=1; print('이름 다름',k,se[s])
for s,k in se.items():
    if s not in sd and k not in D: bad+=1; print('EasyEDA 에만',k,sorted(s))
print('넷',len(D),len(E),'설계<>EasyEDA 불일치',bad)
pin={p:k for k,v in E.items() for p in v}; bad=0
for sig,ball in BALL.items():
    if pin.get('U1.'+ball)!=SIG[sig]: bad+=1; print('6장 불일치',sig,ball,SIG[sig],pin.get('U1.'+ball))
for p,b in SPARE.items():
    if 'U1.'+b in pin and len(E[pin['U1.'+b]])>1: bad+=1; print('남는 핀이 연결됨',p,b)
PW={'GND':'A1 P1 N3 E5 K5 F7 G7 H7 J7 F8 G8 E10 K10 A14 P14 H8 N1 P2 J8','+3V3':'M1 M2 E6 K6 E7 E8 P4 N4 E9','+3V3A':'J9 K9','VDD_SOC':'F6 G6 F9 G9 H9',
 'VDD_PHY0CAP':'J6','VDD_PHY1CAP':'H6','VDD_OTPCAP':'K7','VDD_PMCCAP':'K8','RSTN':'M3','WKUP':'L3','XTALI':'K14','XTALO':'K13','USB0_DP':'L14','USB0_DN':'L13','USB0_VBUS':'L12'}
for n,bs in PW.items():
    for b in bs.split():
        if pin.get('U1.'+b)!=n: bad+=1; print('전원/전용 볼',b,n,pin.get('U1.'+b))
print('6장 대조: 신호',len(BALL),'남는 핀',len(SPARE),'전원·전용',sum(len(v.split()) for v in PW.values()),'불일치',bad)
