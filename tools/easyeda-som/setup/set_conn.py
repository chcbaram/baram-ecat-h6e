# -*- coding: utf-8 -*-
"""배선 시험 결과(핀 배정 A)를 커넥터 핀 번호로 옮겨 conn.json 을 만든다: python3 setup/set_conn.py <Vs시드.txt.json>
두 커넥터 모두 0도. 핀 번호는 아래 줄 왼쪽부터 1~40, 위 줄 오른쪽부터 41~80. J1 은 아래 줄, J2 는 위 줄이 MCU 쪽(i)이다."""
import json,os,sys
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,H)
from nets_som import OUT
A=json.load(open(sys.argv[1]))['A']; C={'J1':{},'J2':{}}
for k,v in A.items():
    j,p=k.split('.'); i=int(p[1:]); low=(p[0]=='i')==(j=='J1'); C[j][i+1 if low else 80-i]=v
sig=[v for c in C.values() for v in c.values() if v not in('GND','+3V3')]; assert all(len(c)==80 for c in C.values()) and sorted(sig)==sorted(OUT),'신호가 빠지거나 겹침'
json.dump({j:{str(n):c[n] for n in range(1,81)} for j,c in C.items()},open(H+'/conn.json','w'),indent=0); print({j:sum(v=='GND' for v in c.values()) for j,c in C.items()},'신호',len(sig))
