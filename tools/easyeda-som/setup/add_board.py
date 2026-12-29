# -*- coding: utf-8 -*-
"""기존 프로젝트에 SoM 회로도(빈 페이지 3개)와 보드 항목을 더한다. 한 번만 실행.
기존 회로도·PCB 파일은 읽기만 한다. 고치는 기존 파일은 .eprj3(문서 목록) 하나다.
EasyEDA 를 닫고 실행한다: python3 setup/add_board.py [프로젝트 폴더]   PCB 는 열고 나서 setup/new_pcb.js 로 만든다."""
import copy,json,os,secrets,sys,time
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import board as K
P=os.path.abspath(sys.argv[1]) if len(sys.argv)>1 else f'{K.ROOT}/hardware/{K.NAME}'; SRC='SCH-ECAT-H6E'
J=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':')); hx=lambda:secrets.token_hex(8); line=lambda a,b:J(a)+'||'+(J(b) if b is not None else '')+'|'
def parse(l):
    a,b=l.rstrip('\n').split('||',1); b=b[:-1] if b.endswith('|') else b; return json.loads(a),(json.loads(b) if b.strip() else None)
if os.path.exists(f'{P}/sch/{K.SCH}'): sys.exit('이미 있음: '+K.SCH)
docs=[]
for l in open(f'{P}/sch/{SRC}/MCU.esch2',encoding='utf-8'):
    if l.strip():
        r=parse(l); docs.append([r]) if r[0]['type']=='DOCHEAD' else docs[-1].append(r)
kind=lambda d:d[0][1]['docType']; title=lambda d:next((b.get('title') for a,b in d if a['type']=='META' and b),None)
page=next(d for d in docs if kind(d)=='SCH_PAGE'); cur={}
for a,b in page[1:]:                       # 파일은 고친 기록이 이어 붙는 형식: 같은 id 는 마지막 것이 지금 상태
    if a.get('id'): cur[a['id']]=(a,b)
live={i:v for i,v in cur.items() if v[1] is not None}
kids=lambda i:[v for v in live.values() if v[1].get('parentId')==i]
at=lambda i,k:next((b.get('value') for a,b in kids(i) if a['type']=='ATTR' and b.get('key')==k),None)
comp=[i for i,v in live.items() if v[0]['type']=='COMPONENT']
FR=next(d[0][1]['uuid'] for d in docs if kind(d)=='DEVICE' and title(d)=='BARAM_A3_2'); sheet=[i for i in comp if at(i,'Device')==FR];   # 포트·전원 심볼도 partId 가 같아 Device 로 고른다
mcu=sorted((i for i in comp if live[i][1]['partId'].startswith('HPM6E8YIGN1')),key=lambda i:live[i][1]['partId'])
assert len(sheet)==1 and len(mcu)==4,(len(sheet),len(mcu)); print('MCU 유닛',[(live[i][1]['partId'],live[i][1]['x'],live[i][1]['y'],at(i,'Designator')) for i in mcu])
now=int(time.time()*1000); day=time.strftime('%Y-%m-%d'); su,bu=hx(),hx(); sheets={}
os.makedirs(f'{P}/sch/{K.SCH}')
for z,name in enumerate(K.PAGES,1):
    u=hx(); rows=[]; t=10
    v={'@Project Name':K.NAME,'@Page Count':str(len(K.PAGES)),'@Page No':str(z),'@Schematic Name':K.SCH,'@Page Name':name,'@Create Date':day,'@Update Date':day,'@Board Name':K.BOARD,'Version':K.REV}
    for i in sheet+(mcu if name=='MCU' else []):
        n=hx()
        for a,b in [live[i]]+kids(i):
            a,b=copy.deepcopy(a),copy.deepcopy(b); t+=1; a['ticket']=t; a.pop('client',None)
            if a['type']=='COMPONENT': a['id']=n
            else:
                a['id']=hx(); b['parentId']=n
                if i in sheet and b.get('key') in v: b['value']=v[b['key']]
            rows.append((a,b))
    lib=[d for d in docs if title(d)=='BARAM_A3_2' or kind(d)=='BLOB' or name=='MCU' and (title(d) or '').startswith(('HPM6E8Y','BGA-196'))]
    head=copy.deepcopy(page[0]); head[0]['ticket']=t+2; head[1].update(uuid=u,updateTime=now,version=str(now))
    if 'user' in head[1]: head[1]['user']={'uuid':u}
    out=[x for d in lib for x in d]+[head,({"type":"META","ticket":t+1,"id":"META"},{"title":name,"schematic":su,"source":"","zIndex":z})]
    cv=[r for r in page if r[0]['type']=='CANVAS'][-1:]; out+=copy.deepcopy(cv)+rows
    open(f'{P}/sch/{K.SCH}/{name}.esch2','w',encoding='utf-8').write('\n'.join(line(a,b) for a,b in out)+'\n')
    sheets[u]=dict(uuid=u,title=name,schematic_uuid=su,zIndex=z,source='',version=str(now),updateTime=now)
ver=page[0][1]['editVersion']
open(f'{P}/sch/{K.SCH}/{K.SCH}.ecfg','w',encoding='utf-8').write(line({"type":"DOCHEAD","ticket":2},{"docType":"SCH","uuid":su,"updateTime":now,"version":str(now),"editVersion":ver})+'\n'+line({"type":"META","ticket":1,"id":"META"},{"title":K.SCH,"source":"","board":bu,"zIndex":None})[:-1])
f=f'{P}/{K.NAME}.eprj3'; e=json.load(open(f,encoding='utf-8')); p=e['profile']; n0={k:len(p[k]) for k in('boards','schematics','sheets','pcbs')}
p['boards'][bu]=dict(uuid=bu,title=K.BOARD,zIndex=len(p['boards'])+1); p['schematics'][su]=dict(uuid=su,name=K.SCH,board=bu,source='',version=str(now),updateTime=now); p['sheets'].update(sheets)
json.dump(e,open(f,'w',encoding='utf-8'),indent=2,ensure_ascii=False); print('목록',n0,'->',{k:len(p[k]) for k in n0})
json.dump({'pages':{s['title']:s['uuid'] for s in sheets.values()},'sch':su,'board':bu,'pcb':''},open((K.H if len(sys.argv)<2 else P)+'/ids.json','w'),indent=1)
