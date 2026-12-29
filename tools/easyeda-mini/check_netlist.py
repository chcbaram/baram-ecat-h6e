"""EasyEDA 넷리스트(build/easyeda.net) <-> 설계(build/netlist.json) <-> 데이터시트에서 옮긴 핵심 연결(expect.py) 대조. python3 check_netlist.py"""
import re,json,os,sys
import board as K
OUT=K.B[:-1]
t=open(OUT+'/easyeda.net',encoding='utf-8-sig').read().replace('\r','')
E={}
for m in re.finditer(r'^\(\n(.*?)\n\)',t,re.S|re.M):
    L=m[1].split('\n'); E[L[0].strip()]={re.match(r'(\S+?)-(\S+)',x)[0].replace('-','.',1) for x in L[1:] if x.strip()}
D={k:set(v) for k,v in json.load(open(OUT+'/netlist.json')).items()}
D={k:v for k,v in D.items() if len(v)>1 or not k.startswith('$')}; E={k:v for k,v in E.items() if len(v)>1 or not k.startswith('$')}
bad=0; sd={frozenset(v):k for k,v in D.items()}; se={frozenset(v):k for k,v in E.items()}
for s,k in sd.items():
    if s not in se: bad+=1; print('설계에만',k,sorted(s-E.get(k,set())),'<>',sorted(E.get(k,set())-s))
    elif not k.startswith('$') and se[s]!=k: bad+=1; print('이름 다름',k,se[s])
for s,k in se.items():
    if s not in sd and k not in D: bad+=1; print('EasyEDA 에만',k,sorted(s))
print('넷',len(D),len(E),'설계<>EasyEDA 불일치',bad); total=bad
pin={p:k for k,v in E.items() for p in v}
# 핵심 연결. expect.py 는 회로도 생성 코드와 따로, 각 부품 데이터시트의 핀 번호를 보고 손으로 적는다
try: import expect as X
except ImportError: sys.exit('expect.py 가 없어 핵심 연결은 대조하지 않았다')
bad=0
for r,(name,m) in getattr(X,'PINMAP',{}).items():   # 부품 하나의 핀 배정표 전체
    k=0
    for n,want in m.items():
        if pin.get(f'{r}.{n}')!=want: k+=1; print(name,r,n,'표:',want,'회로:',pin.get(f'{r}.{n}'))
    print('핀 배정표',name,len(m),'핀, 불일치',k); total+=k
for k,v in X.NETS.items():   # 이 핀들만 있어야 한다
    if E.get(k)!=set(v.split()): bad+=1; print('연결 다름',k,sorted(E.get(k,set())^set(v.split())))
for k,v in X.POWER.items():   # 이 핀들은 꼭 있어야 한다
    m=set(v.split())-E.get(k,set())
    if m: bad+=1; print('전원 핀 빠짐',k,sorted(m))
one=[k for k,v in E.items() if len(v)==1]; bad+=len(one); print('핵심 연결',len(X.NETS)+len(X.POWER),'넷, 불일치',bad,'핀이 하나뿐인 넷',one); total+=bad
print('합계 오류',total)
