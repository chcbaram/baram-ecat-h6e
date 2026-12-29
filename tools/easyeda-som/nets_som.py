# -*- coding: utf-8 -*-
"""SoM 의 신호 이름과 커넥터 핀 배정.
신호 이름은 기존 보드(tools/easyeda/doc6.py: 핸드오프 6장 + docs/changes.md)를 그대로 읽는다. 커넥터 배정은 conn.json(배선 시험이 고른 결과)."""
import os,sys,json
H=os.path.dirname(os.path.abspath(__file__)); sys.path.append(os.path.dirname(H)+'/easyeda')
from doc6 import SIG,SPARE,BALL
INNER=[n for n in SIG.values() if n.startswith(('FLASH_','EE_','XTAL')) or 'RBIAS' in n]   # SoM 안에서만 쓰는 신호
OUT=[n for n in SIG.values() if n not in INNER]                                              # 커넥터로 나가는 신호 126개
CONN=json.load(open(H+'/conn.json')) if os.path.exists(H+'/conn.json') else {}                # {'J1': {'1': 'JTAG_TDO', ...}, 'J2': {...}}
