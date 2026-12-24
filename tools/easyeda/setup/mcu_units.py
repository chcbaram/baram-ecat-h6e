import json,os,secrets,copy
F=os.path.expanduser('~/hdd/git/baram-ecat-h6e/hardware/BARAM-ECAT-H6E/sch/SCH-ECAT-H6E/MCU.esch2')
def parse(l):
    a,b=l.rstrip('\n').split('||',1); return json.loads(a),json.loads(b[:-1] if b.endswith('|') else b)
def dump(x): return '||'.join(json.dumps(y,ensure_ascii=False,separators=(',',':')) for y in x)+'|'
hx=lambda:secrets.token_hex(8)
L=[parse(l) for l in open(F) if l.strip()]
docs=[];
for r in L:
    if r[0]['type']=='DOCHEAD': docs.append([r])
    else: docs[-1].append(r)
def kind(d): return d[0][1]['docType']
def title(d): return next((b.get('title','') for a,b in d if a['type']=='META'),'')
docs=[d for d in docs if not title(d).startswith(('USBLC6','SOT-23-6'))]
BASE='HPM6E8YIGN1_C49451876'
sym=[d for d in docs if kind(d)=='SYMBOL' and title(d)==BASE][0]
# collect pins
pins={};order=[]
for a,b in sym:
    if a['type']=='PIN': pins[a['id']]={'rec':b,'at':{}}
for a,b in sym:
    if a['type']=='ATTR' and b.get('parentId') in pins: pins[b['parentId']]['at'][b['key']]=b
num={p['at']['Pin Number']['value']:p for p in pins.values()}
name={k:p['at']['Pin Name']['value'] for k,p in num.items()}
assert len(num)==196
def side(p):
    r=p['rec']; x,y=r['x'],r['y']
    return 'L' if x==-110 else 'R' if x==110 else 'T' if y==580 else 'B'
T={}
for p in num.values():
    s=side(p)
    if s not in T: T[s]={'rot':p['rec']['rotation'],'len':p['rec']['length'],'at':{k:(v['x']-p['rec']['x'],v['y']-p['rec']['y'],v['rotation'],v['align']) for k,v in p['at'].items()}}
print({k:v for k,v in T.items()})
by={}
for k,n in name.items(): by.setdefault(n,[]).append(k)
import re
key=lambda b:(b[0],int(b[1:]))
def P(pre,a,b): return [by[f'{pre}{i:02d}'][0] for i in range(a,b+1)]
def N(*ns): return [k for n in ns for k in sorted(by[n],key=key)]
G=[None]
U={}
U[1]=dict(w=100,L=N('VIO_B01','DCDC_IN','VPMC','VBAT','VPLL/VUSB')+G+G+N('VANA','VREFH'),
  R=N('DCDC_LP')+G+N('VDD_SOC')+G+N('VDD_PMCCAP')+G+N('VDD_OTPCAP')+G+N('VDD_PHY0CAP')+G+N('VDD_PHY1CAP'),
  B=N('VSS','VSSA','VREFL','DCDC_GND'))
U[2]=dict(w=70,L=N('RSTN','WKUP')+G+N('XTALI','XTALO')+G+N('USB0_DP','USB0_DN','USB0_VBUS')+G+P('PA',0,9),
  R=P('PA',20,23)+P('PA',27,29)+G+G+P('PA',16,19)+P('PA',24,26)+G+G+P('PA',30,31))
U[3]=dict(w=70,L=P('PF',0,7)+G+P('PF',8,15)+G+P('PF',16,23),R=P('PC',0,7)+G+P('PC',8,15)+G+P('PC',16,23))
U[4]=dict(w=70,L=P('PC',24,31)+G+P('PB',24,31)+G+P('PB',0,7)+G+P('PB',8,11)+G+P('PF',24,31),
  R=P('PD',0,7)+G+P('PD',8,15)+G+P('PD',16,23)+G+P('PD',24,31)+G+P('PE',0,5))
used=[k for u in U.values() for s in 'LRB' for k in u.get(s,[]) if k]
assert len(used)==196 and set(used)==set(num),(len(used),set(num)-set(used))
geo={}
out=[];tk=1;z=1
def add(t,id,b):
    global tk
    tk+=1; out.append(({"type":t,"ticket":tk,"id":id},b))
eid=0
def E():
    global eid
    eid+=1; return f'e{eid}'
for u,d in U.items():
    pid=f'{BASE}.{u}'; w=d['w']; rows=max(len(d['L']),len(d['R']))
    top=(rows//2)*10; ytop=top+20; ybot=top-(rows-1)*10-20-(40 if u==1 else 0)
    d['bbox']=(-w,ybot,w,ytop)
    add('PART',pid,{"BBOX":[-w,ybot,w,ytop],"title":pid})
    base={"partId":pid,"groupId":"","locked":False}
    at=lambda k,v:{**base,"zIndex":1,"parentId":"","key":k,"value":v,"keyVisible":False,"valueVisible":False,"x":None,"y":None,"rotation":0,"color":None,"fillColor":None,"fontFamily":None,"fontSize":None,"strikeout":False,"underline":False,"italic":False,"fontWeight":False,"align":"LEFT_BOTTOM","version":"2.0","yAxisDirection":"up"}
    add('ATTR',E(),at('Symbol',BASE)); add('ATTR',E(),at('Designator','U?'))
    add('RECT',E(),{**base,"zIndex":3,"dotX1":-w,"dotY1":ytop,"dotX2":w,"dotY2":ybot,"radiusX":0,"radiusY":0,"rotation":0,"strokeColor":None,"strokeStyle":None,"fillColor":None,"strokeWidth":None,"fillStyle":None,"yAxisDirection":"up"})
    add('ELLIPSE',E(),{**base,"zIndex":4,"centerX":-w+5,"centerY":ytop-5,"radiusX":1.5,"radiusY":-1.5,"rotation":0,"strokeColor":None,"strokeStyle":None,"fillColor":None,"strokeWidth":None,"fillStyle":None,"yAxisDirection":"up"})
    g=[]
    zz=5
    for s in 'LRB':
        lst=d.get(s,[])
        for i,k in enumerate(lst):
            if not k: continue
            if s=='B': x,y=(i-(len(lst)-1)//2)*10,ybot-10
            else: x,y=(-w-10 if s=='L' else w+10),top-i*10
            t=T[s]; p=num[k]; e=E()
            r=copy.deepcopy(p['rec']); r.update(partId=pid,x=x,y=y,rotation=t['rot'],length=t['len'],zIndex=zz); zz+=1
            add('PIN',e,r)
            for key_,v in p['at'].items():
                dx,dy,ro,al=t['at'][key_]; v=copy.deepcopy(v); v.update(partId=pid,parentId=e,x=x+dx,y=y+dy,rotation=ro,align=al,zIndex=zz); zz+=1
                add('ATTR',E(),v)
            g.append([k,name[k],x,y,{'L':'left','R':'right','B':'bottom'}[s]])
    geo[u]={'pins':g,'box':d['bbox']}
json.dump(geo,open('mcu_geo.json','w'))
head,meta,canvas=sym[0],[r for r in sym if r[0]['type']=='META'][0],[r for r in sym if r[0]['type']=='CANVAS'][0]
meta[0]['ticket']=tk+1; head[0]['ticket']=tk+2; head[1]['updateTime']=1798126600000; head[1]['version']='1798126600000'
sym[:]=[head,meta,canvas]+out
# page
pg=[d for d in docs if kind(d)=='SCH_PAGE'][0]
SHEET=[a['id'] for a,b in pg if a['type']=='COMPONENT' and b['partId']=='pid8a0e77bacb214e'][0]
uid=[a['id'] for a,b in pg if a['type']=='COMPONENT' and b['partId'].startswith(BASE)][0]
rows=[r for r in pg if r[0].get('id')==uid or r[1].get('parentId')==uid]
keep=[r for r in pg if r[0]['type'] in('DOCHEAD','META','CANVAS') or r[0].get('id')==SHEET or r[1].get('parentId')==SHEET]
t=2000; POS={1:(830,450),2:(290,980),3:(830,960),4:(1370,880)}
for u,(cx,cy) in POS.items():
    top=(510 if u==1 else 1090); cy=top-geo[u]['box'][3]; POS[u]=(cx,cy)
    nid=hx()
    for a,b in rows:
        a=dict(a);b=copy.deepcopy(b);t+=1;a['ticket']=t
        if a['type']=='COMPONENT': a['id']=nid;b.update(partId=f'{BASE}.{u}',x=cx,y=cy)
        else:
            a['id']=hx();b['parentId']=nid
            if b['key']=='Designator': b.update(x=cx-geo[u]['box'][2],y=top+10,value='U1')
            if b['key']=='Name': b.update(x=cx-geo[u]['box'][2]+40,y=top+10,rotation=0)
            if b['key']=='Unique ID': b['value']='gge1'
        keep.append((a,b))
keep[0][0]['ticket']=t+1; keep[0][1]['updateTime']=1798126600000; keep[0][1]['version']='1798126600000'
pg[:]=keep
open(F,'w').write('\n'.join(dump(r) for d in docs for r in d)+'\n')
json.dump(POS,open('mcu_pos.json','w')); print(POS,{u:g['box'] for u,g in geo.items()},[ (kind(d),title(d)) for d in docs])
