# -*- coding: utf-8 -*-
"""PCB 파일(.epcb2)의 물리 적층을 board.json 의 층 수에 맞춘다: 4층 JLC04161H-7628, 6층 JLC06161H-3313. python3 pcb/stackup.py <파일.epcb2>
EasyEDA 는 구리 층 수를 4나 6으로 바꿔도 물리 적층(LAYER_PHYS)은 2층 그대로 둔다. 다른 기록은 건드리지 않는다."""
import json,os,sys
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import board
MM=1/.0254
# 층 번호: (재질, 두께 mm, 유전율, 손실, zIndex)
_c=lambda i,t=.0152:(None,t,None,None,i*1000)
S={4:{1:_c(1,.035),361:('7628',.2104,4.4,.02,1001),15:_c(2),362:('FR4',1.065,4.6,.02,2001),16:_c(3),363:('7628',.2104,4.4,.02,3001),2:_c(9,.035)},   # JLC04161H-7628
   6:{1:_c(1,.035),361:('3313',.0994,4.1,.02,1001),15:_c(2),362:('FR4',.55,4.6,.02,2001),16:_c(3),363:('2116',.1088,4.16,.02,3001),17:_c(4),364:('FR4',.55,4.6,.02,4001),18:_c(5),365:('3313',.0994,4.1,.02,5001),2:_c(9,.035)}}   # JLC06161H-3313
if board.NL==2: sys.exit('2층은 바꿀 것이 없다')
S=S[board.NL]
def main(p):
    L=open(p,encoding='utf-8',newline='').read().split('\n'); H=[json.loads(l.split('||',1)[0]) if l else {} for l in L]
    a=max(i for i,l in enumerate(L) if H[i].get('type')=='DOCHEAD' and '"docType":"PCB"' in l); b=next((i for i in range(a+1,len(L)) if H[i].get('type')=='DOCHEAD'),len(L))
    at={H[i]['id']:i for i in range(a,b) if H[i].get('type') in('LAYER','LAYER_PHYS')}; t=max(h.get('ticket',0) for h in H[a:b]); new=[]
    def put(ty,k,d):
        nonlocal t
        i=at.get(f'["{ty}",{k}]'); body=json.dumps(d,ensure_ascii=False,separators=(',',':'))
        if i is not None and json.loads(L[i].split('||',1)[1].rstrip('|\r'))==d: return
        t+=1; line=json.dumps({'type':ty,'ticket':t,'id':f'["{ty}",{k}]'},separators=(',',':'))+'||'+body+'|'
        if i is None: new.append(line)
        else: L[i]=line
        print('바꿈' if i is not None else '추가',line[:200])
    for k in sorted(k for k in S if k>300):
        if f'["LAYER",{k}]' not in at: put('LAYER',k,dict(layerId=k,layerType='SUBSTRATE',layerName=f'Dielectric{k-360}',use=False,show=False,locked=False,activeColor='#000000',activateTransparency=1,inactiveColor='#000000',inactiveTransparency=.5))
    for k,(m,h,e,s,z) in S.items(): put('LAYER_PHYS',k,dict(material=m,thickness=round(h*MM,3),permittivity=e,lossTangent=s,isKeepIsland=True,zIndex=z))
    j=max(i for k,i in at.items() if 'PHYS' in k)+1; L[j:j]=new; open(p,'w',encoding='utf-8',newline='').write('\n'.join(L))
    print('전체 두께(솔더마스크 제외) %.3f mm'%sum(v[1] for v in S.values()))
main(sys.argv[1])
