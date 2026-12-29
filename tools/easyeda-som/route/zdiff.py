# -*- coding: utf-8 -*-
"""차동 페어 임피던스(윗면/아랫면 마이크로스트립)를 2차원 전기장 계산으로 구한다. python3 route/zdiff.py
조건은 JLCPCB 계산기 안내의 값: 외층 구리 1.6 mil, 윗변 = 밑변 - 0.7 mil, 솔더마스크 유전율 3.8, 기판 위 1.2 mil, 선 위 0.6 mil. 3313 은 0.0994 mm, 4.1"""
import numpy as np, math, sys
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import spsolve
MIL=.0254; H,ER=.0994,4.1; T=1.6*MIL; ET=.7*MIL; MK,M1,M2=3.8,1.2*MIL,.6*MIL
def axis(pts,step,end,g=1.12):   # pts(경계)마다 격자선이 지나가게 하고, 마지막 경계 밖은 점점 성기게
    pts=sorted({round(p,7) for p in pts if p>=0}|{0.}); a=[0.]
    for p,q in zip(pts,pts[1:]): a+=list(np.linspace(p,q,max(1,math.ceil((q-p)/step-1e-6))+1)[1:])
    d=step
    while a[-1]<end: d*=g; a.append(a[-1]+d)
    return np.array(a)
def solve(w,s,h=H,er=ER,t=T,et=ET,mask=True,cop=None,single=False,st=.0025):
    """w 밑변 폭, s 밑변 간격, cop 옆 GND 동박까지 거리(없으면 None). 대칭면이 x=0(홀수 모드면 0 V)"""
    x0=0 if single else s/2; x1=x0+(w/2 if single else w); k=et/2
    X=axis([x0-M2,x0,x0+k,x1-k,x1,x1+M2,x1+.25]+([x1+cop,x1+cop+.1] if cop else []),st,max(3,x1+20*h)); Y=axis([h,h+t,h+M1,h+t+M2,h+t+.06],st,max(3,20*h)); nx,ny=len(X),len(Y)
    xc,yc=(X[1:]+X[:-1])/2,(Y[1:]+Y[:-1])/2; CX,CY=np.meshgrid(xc,yc); GX,GY=np.meshgrid(X,Y); e=1e-9
    def inside(GX,GY,gr=0,top=0):   # 사다리꼴 도체(솔더마스크 두께만큼 부풀린 것도)
        k=np.clip((GY-h)/max(t,1e-9),0,1)*et/2; L=(-9 if single else x0+k-gr); return (GX>=L-e)&(GX<=x1-k+gr+e)&(GY>=h-e)&(GY<=h+t+top+e)
    E=np.where(CY<h,er,1.)
    if mask: E=np.where((CY>h)&((CY<h+M1)|inside(CX,CY,M2,M2)),MK,E)
    trace=inside(GX,GY); fix=trace|(GY<e)|(GY>Y[-1]-e)|(GX>X[-1]-e); V=np.where(trace,1.,0.)
    if not single: fix|=GX<e
    if cop is not None: g=(GX>=x1+cop-e)&(GY>=h-e)&(GY<=h+t+e); fix|=g
    def cap(E):
        dx,dy=np.diff(X),np.diff(Y); idx=np.arange(nx*ny).reshape(ny,nx); P=np.zeros((ny+1,nx+1)); P[1:-1,1:-1]=E
        DX=np.r_[0,dx,0]; DY=np.r_[0,dy,0]
        gx=(P[:-1,1:-1]*DY[:-1,None]+P[1:,1:-1]*DY[1:,None])/2/dx[None,:]; gy=(P[1:-1,:-1]*DX[None,:-1]+P[1:-1,1:]*DX[None,1:])/2/dy[:,None]
        a,b=idx[:,:-1].ravel(),idx[:,1:].ravel(); c,d=idx[:-1].ravel(),idx[1:].ravel(); I=np.r_[a,c]; J=np.r_[b,d]; G=np.r_[gx.ravel(),gy.ravel()]
        A=csr_matrix((np.r_[-G,-G,G,G],(np.r_[I,J,I,J],np.r_[J,I,I,J])),shape=(nx*ny,)*2); f=fix.ravel(); v=V.ravel().copy(); fr=~f
        v[fr]=spsolve(A[fr][:,fr],-A[fr][:,f]@v[f]); assert trace.any() and np.isfinite(v).all(); return float((G*(v[I]-v[J])**2).sum())*8.8541878e-12
    C,C0=cap(E),cap(np.ones_like(E))
    if single: C*=2; C0*=2
    z=1/(299792458*math.sqrt(C*C0)); return (z if single else 2*z),C/C0
def hammerstad(w,h,er):   # 두께 0 마이크로스트립 공식(Hammerstad-Jensen, 오차 0.2% 이내)
    u=w/h; a=1+math.log((u**4+(u/52)**2)/(u**4+.432))/49+math.log(1+(u/18.1)**3)/18.7; b=.564*((er-.9)/(er+3))**.053; ee=(er+1)/2+(er-1)/2*(1+10/u)**(-a*b)
    f=6+(2*math.pi-6)*math.exp(-(30.666/u)**.7528); return 376.73/(2*math.pi)*math.log(f/u+math.sqrt(1+(2/u)**2))/math.sqrt(ee)
if __name__=='__main__':
    print('검산(두께 0 단일 선): 계산 / 공식')
    for w in(.1,.18,.3): print('  폭',w,round(solve(w,0,t=0,et=0,mask=False,single=True,st=.002)[0],1),round(hammerstad(w,H,ER),1))
    for n,w,s,z in(('이더넷',.12,.18,100),('USB',.14,.16,90)):
        a=solve(w,s)[0]; print(n,w,s,'목표',z,'->',round(a,1),'(%+.1f%%)'%((a/z-1)*100),'격자 반으로',round(solve(w,s,st=.00125)[0],1))
        print('   옆 GND 동박 0.20 / 0.25 / 0.30:',[round(solve(w,s,cop=c)[0],1) for c in(.2,.25,.3)],'| 간격이 0.1 넓은 곳',round(solve(w,s+.1)[0],1),'| 솔더마스크 없이',round(solve(w,s,mask=False)[0],1))
        print('   폭 ±0.02:',[round(solve(w+d,s-d)[0],1) for d in(-.02,.02)],'| 유전체 두께 ±10%:',[round(solve(w,s,h=H*k)[0],1) for k in(.9,1.1)],'| 유전율 ±0.2:',[round(solve(w,s,er=ER+k)[0],1) for k in(.2,-.2)])
