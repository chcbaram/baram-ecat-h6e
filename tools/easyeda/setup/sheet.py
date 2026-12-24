import json,sys,secrets,re,glob,os
F=os.path.expanduser('~/hdd/git/baram-ecat-h6e/hardware/BARAM-ECAT-H6E/sch/SCH-ECAT-H6E/')
def parse(l):
    a,b=l.rstrip('\n').split('||',1); return json.loads(a),json.loads(b[:-1] if b.endswith('|') else b)
def dump(a,b): return json.dumps(a,ensure_ascii=False,separators=(',',':'))+'||'+json.dumps(b,ensure_ascii=False,separators=(',',':'))+'|'
hx=lambda:secrets.token_hex(8)
src=[parse(l) for l in open('baram_a3_2.sym') if l.strip()]
i=[k for k,(a,b) in enumerate(src) if a['type']=='DOCHEAD']
sym=src[i[0]+1:i[1]]; blob=src[i[1]+1:]
SU,DU='b0914d57f337f400','b2739e0ff32d040c'
def neg(o,k):
    if o.get(k) is not None: o[k]=0 if o[k]==0 else -o[k]
def flip(a,b):
    t=a['type']
    if t in('ATTR','TEXT'): neg(b,'y')
    elif t=='CANVAS': neg(b,'originY')
    elif t in('OBJ','TABLE'): neg(b,'startY')
    elif t=='RECT':
        neg(b,'dotY1');neg(b,'dotY2')
        if isinstance(b.get('text'),dict): neg(b['text'],'y')
    elif t=='POLY':
        for p in b['points']:
            if isinstance(p,dict): neg(p,'y')
            else: raise SystemExit('poly fmt '+str(b)[:200])
    else: return
    b['yAxisDirection']='up'
now=1798126400000
def head(dt,u,t): return {"type":"DOCHEAD","ticket":t},{"docType":dt,"client":"fe7c68b674e64b8c","uuid":u,"updateTime":now,"version":str(now),"editVersion":"4.1.140","user":{"uuid":SU if dt=='BLOB' else u}}
out=[]; n=len(sym)+2
out.append(head('SYMBOL',SU,n))
out.append(({"type":"META","ticket":n-1,"id":"META"},{"title":"BARAM_A3_2","description":"","tags":[],"docType":20,"source":"0914d57f337f400eb4a2bd0be446be47|fd925572692942ee9556d1b156f8c683"}))
ats=[]
for a,b in sym:
    a.pop('client',None)
    if a['type']=='ATTR':
        b.pop('version',None); b['parentId']=b['partId']
        if b['key']=='Symbol': b['value']=SU
    flip(a,b); out.append((a,b))
    if a['type']=='ATTR': ats.append(b)
dev=json.load(open('baram_a3_2.dev.json')); at=dict(dev['property']['otherProperty']); at['Symbol']=SU
at['Add into BOM']='no' if False else at.get('Add into BOM')
at={k:v for k,v in at.items() if v is not None}
out.append(head('DEVICE',DU,6)); out.append(({"type":"META","ticket":5,"id":"META"},{"title":"BARAM_A3_2","tags":[],"source":"2739e0ff32d040c688dc18921fdb6778|fd925572692942ee9556d1b156f8c683","images":[""],"attributes":at}))
out.append(head('BLOB','BLOB',2))
for a,b in blob: a.pop('client',None); a['ticket']=1; out.append((a,b))
lib=[dump(*x) for x in out]
for f in glob.glob(F+'*.esch2'):
    L=[parse(l) for l in open(f) if l.strip()]
    k=[j for j,(a,b) in enumerate(L) if a['type']=='DOCHEAD' and b['docType']=='SCH_PAGE'][0]
    pg=L[k:]; assert not [1 for a,b in pg if a['type'] in('WIRE','TEXT')]
    meta=[x for x in pg if x[0]['type']=='META'][0]
    cid=hx(); t=meta[0]['ticket']+1
    new=[pg[0],meta,({"type":"COMPONENT","ticket":t,"id":cid},{"partId":"pid8a0e77bacb214e","x":0,"y":0,"rotation":0,"isMirror":False,"attrs":{"Footprints":"[]","Devices":"[]","DeviceName":None,"FootprintName":None},"zIndex":None,"yAxisDirection":"up"})]
    def A(key,val,s=None,z=1):
        global t
        t+=1; al=(s or {}).get('align')
        d={"x":s and s['x'],"y":s and s['y'],"rotation":s and s['rotation'],"color":None,"fontFamily":None,"fontSize":s and s['fontSize'],"fontWeight":None,"italic":None,"underline":None,"align":al,"value":val,"keyVisible":None,"valueVisible":None,"key":key,"fillColor":None,"parentId":cid,"zIndex":z,"yAxisDirection":"up"}
        if s: d['locked']=False
        new.append(({"type":"ATTR","ticket":t,"id":hx()},d))
    for z,b in enumerate(ats,1): A(b['key'],SU if b['key']=='Symbol' else None,b,z)
    A('Device',DU,None,90)
    for z,key in enumerate(['Name','Description','@Create Time','@Update Time','@Board Name'],91): A(key,None,None,z)
    new[0][0]['ticket']=t+1; new[0][1]['updateTime']=now; new[0][1]['version']=str(now)
    open(f,'w').write('\n'.join(lib+[dump(*x) for x in new])+'\n')
    print(os.path.basename(f),len(new))
