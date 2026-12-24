"""내층 면이 비아 사이에서 끊기지 않는지 계산한다(EasyEDA 면 채움과 같은 규칙: 외곽 선폭 0.2, 비아 간격 0.102, 나머지 0.254).
python3 route/planes.py <routes.json> [그림.png] [여유 mm]"""
import sys,os,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from scipy import ndimage as nd; from PIL import Image,ImageDraw
import model,check; from zones import ZONES
K=40; LW=.1016   # 1 mm 당 칸, 외곽 선폭 절반
def run(R,png=None,neck=0):
    Q=check.shapes(model.build(),R); par=list(range(len(Q)))
    def fd(i):
        while par[i]!=i: par[i]=par[par[i]]; i=par[i]
        return i
    W,H=int(90*K),int(68.58*K); bad=[]; pics={}
    for l,n,z in ZONES:
        im=Image.new('1',(W,H),0); d=ImageDraw.Draw(im); d.polygon([(x*K,y*K) for x,y in z],fill=1)
        a=nd.binary_erosion(np.array(im),iterations=1) if 0 else np.array(im)
        ob=Image.new('1',(W,H),0); o=ImageDraw.Draw(ob)
        def disc(x,y,r): o.ellipse(((x-r)*K,(y-r)*K,(x+r)*K,(y+r)*K),fill=1)
        for L,k,w in ZONES:                                  # 먼저 채우는 작은 구역을 뺀다
            if L==l and k!=n and n=='+3V3':
                P=[(x*K,y*K) for x,y in w]; o.polygon(P,fill=1); r=(.254+LW)*K; o.line(P+P[:2],fill=1,width=int(2*r)); [o.ellipse((x-r,y-r,x+r,y+r),fill=1) for x,y in P]
        for q in Q:
            if l not in q.L or q.net==n and q.net: continue
            c=(.102 if q.k=='via' else .254)+LW+neck
            if q.poly:
                P=[(x*K,y*K) for x,y in q.P]; o.polygon(P,fill=1); r=c*K; o.line(P+P[:2],fill=1,width=int(2*r)); [o.ellipse((x-r,y-r,x+r,y+r),fill=1) for x,y in P]
            else:
                for x,y in q.P: disc(x,y,q.r+c)
        a&=~np.array(ob); lab,m=nd.label(a); F={}
        for qi,q in enumerate(Q):
            if q.net==n and l in q.L and (q.k=='via' or q.hole):
                x,y=check.mid(q); r=.2; s=lab[int((y-r)*K):int((y+r)*K)+1,int((x-r)*K):int((x+r)*K)+1]; s=s[s>0]; F.setdefault(int(np.bincount(s).argmax()) if len(s) else -1-qi,[]).append(qi)
        for v in F.values():
            for i in v[1:]: par[fd(v[0])]=fd(i)
        pics[l,n]=a
    # 바깥층 동박까지 합쳐서 실제로 갈라진 조각만 남긴다
    for n in {n for _,n,_ in ZONES}:
        g=[i for i,q in enumerate(Q) if q.net==n]
        for a in range(len(g)):
            for b in g[a+1:]:
                p,q=Q[g[a]],Q[b]
                if p.L&q.L and p.bb[0]<=q.bb[2]+.01 and q.bb[0]<=p.bb[2]+.01 and p.bb[1]<=q.bb[3]+.01 and q.bb[1]<=p.bb[3]+.01 and fd(g[a])!=fd(b) and check.dist(p,q)<=.001: par[fd(g[a])]=fd(b)
        c={}
        for i in g: c.setdefault(fd(i),[]).append(i)
        c=sorted((v for v in c.values() if any(Q[i].k=='pad' for i in v)),key=lambda v:-len(v))
        for v in c[1:]: bad.append((n,[(Q[i].name if Q[i].k=='pad' else Q[i].k,)+tuple(round(t,2) for t in check.mid(Q[i])) for i in v if Q[i].k in('pad','via')][:8]))
    if png:
        im=np.zeros((H,W,3),np.uint8); C={'+3V3':(170,60,50),'+5V':(140,120,30),'VDD_SOC':(70,110,230)}
        for (l,n),a in pics.items():
            if l==16: im[a]=C[n]
        Image.fromarray(im[int(24*K):int(48*K),int(37*K):int(58*K)]).save(png)
    return bad
if __name__=='__main__':
    R=json.load(open(sys.argv[1])); b=run(R,sys.argv[2] if len(sys.argv)>2 else None,float(sys.argv[3]) if len(sys.argv)>3 else 0)
    for x in b: print('끊김',*x)
    print('면 끊김',len(b))
