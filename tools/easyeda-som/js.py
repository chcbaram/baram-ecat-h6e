# -*- coding: utf-8 -*-
"""EasyEDA 에서 실행할 스크립트에 이 보드의 값을 채운다: python3 js.py pcb/drc.js [이름=값 ...] -> build/js/pcb_drc.js (invoke 의 codeFile)
인자 없이 부르면 전부 만든다. 예: python3 js.py setup/fp_read.js 'IDS=["C165948"]'"""
import sys,os,glob
import board as K
A=[a for a in sys.argv[1:] if '=' not in a]; V=dict(a.split('=',1) for a in sys.argv[1:] if '=' in a); O=K.B+'js/'; os.makedirs(O,exist_ok=True)
if not A: A=sorted(os.path.relpath(f,K.H) for d in('','pcb/','route/','setup/') for f in glob.glob(K.H+'/'+d+'*.js') if '{{IDS}}' not in open(f,encoding='utf-8').read())
for a in A:
    if '{{PCB}}' in open(f'{K.H}/{a}',encoding='utf-8').read() and not K.JS['{{PCB}}']: print('건너뜀(ids.json 에 pcb 없음)',a); continue
    f=O+a.replace('/','_'); open(f,'w',encoding='utf-8').write(K.render(open(f'{K.H}/{a}',encoding='utf-8').read(),**V)); print(f)
