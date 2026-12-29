# -*- coding: utf-8 -*-
"""보드마다 다른 값을 한곳에서 읽는다: board.json(사람이 쓴다), ids.json(setup/new_project.py 가 만든다).
단위 mm, 원점은 보드 중심, 위가 +y."""
import json,os
H=os.path.dirname(os.path.abspath(__file__)); B=H+'/build/'; ROOT=os.path.dirname(os.path.dirname(H)); os.makedirs(B,exist_ok=True)
J=json.load(open(H+'/board.json',encoding='utf-8')); NAME,REV=J['name'],J['rev']
IDS=json.load(open(H+'/ids.json')) if os.path.exists(H+'/ids.json') else {'pages':{},'pcb':''}
NL=J.get('layers',4); CU={2:(1,2),4:(1,15,16,2),6:(1,15,16,17,18,2)}[NL]   # 구리 층(위에서부터): 1 윗면, 15~18 L2~L5, 2 아랫면
W,HT=map(float,J['size']); EX,EY=W/2,HT/2; CORNER=J.get('corner',2)
HOLE=dict(dict(inset=3,d=3.2,pad=5.4,keep=3.1),**J.get('hole',{}))   # M3 서포트
SCH,BOARD,PCBN,PAGES=J['schematic'],J['board'],J['pcb_name'],J['pages']
JS={'{{PAGE_CONN}}':IDS.get('pages',{}).get('CONN',''),'{{PCB}}':IDS.get('pcb',''),'{{BUILD}}':B,'{{SCH}}':SCH,'{{BOARD}}':BOARD,'{{PCBN}}':PCBN,'{{EX}}':repr(EX),'{{EY}}':repr(EY),'{{LAYERS}}':str(NL)}
def render(t,**kv):   # JS 안의 {{이름}} 을 보드 값으로 바꾼다
    for k,v in {**JS,**{'{{%s}}'%k:v for k,v in kv.items()}}.items(): t=t.replace(k,str(v))
    if '{{' in t: raise SystemExit('채우지 못한 값: '+t[t.index('{{'):][:40])
    return t
def font(size):
    from PIL import ImageFont
    for f in('/System/Library/Fonts/Supplemental/Arial Unicode.ttf','/usr/share/fonts/truetype/nanum/NanumGothic.ttf','C:/Windows/Fonts/malgun.ttf'):
        if os.path.exists(f): return ImageFont.truetype(f,size)
    return ImageFont.load_default(size=size)
