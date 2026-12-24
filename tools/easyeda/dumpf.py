import json,sys,collections
def load(F):
    R=[];cur=None
    for l in open(F):
        if '||' not in l: continue
        a,b=l.rstrip('\n').split('||',1); b=b[:-1] if b.endswith('|') else b
        if not b: continue
        a=json.loads(a);b=json.loads(b)
        if a['type']=='DOCHEAD': cur=b['docType']
        R.append((cur,a,b))
    return R
if __name__=='__main__':
  for F in sys.argv[1:]:
    R=[r for r in load(F) if r[0]=='SCH_PAGE']
    print(F,collections.Counter(a['type'] for _,a,b in R))
    D={b['parentId']:b['value'] for _,a,b in R if a['type']=='ATTR' and b.get('key')=='Designator'}
    print(' ',[(D.get(a['id']),b['partId'][:14],b['x'],b['y'],b['rotation'],b['isMirror']) for _,a,b in R if a['type']=='COMPONENT'][:60])
