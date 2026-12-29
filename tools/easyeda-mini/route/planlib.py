# -*- coding: utf-8 -*-
"""plan.py(이 보드의 배선 계획)가 쓰는 도구와 기본값. plan.py 첫 줄에 `from planlib import *`
단위 mm, 보드 중심 원점. 층 번호: 1=L1(부품), 15=L2(GND 통판), 16=L3(전원 영역), 2=L4. 2층 보드는 1=윗면, 2=아랫면(GND)"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import rt
P=rt.load(); N={}
for p in P: N.setdefault(p.name,p)
segs,vias=[],[]     # 손배선: [넷,층,x1,y1,x2,y2,폭], [넷,x,y,구멍,지름]
def box(a,b,c,d): return [(a,b),(c,b),(c,d),(a,d)]
def pt(a):          # 'U1.3' 은 패드 중심, (x,y) 는 그대로
    if isinstance(a,str): p=N[a]; return p.x,p.y
    return a
def path(net,w,*pts,l=1):
    q=[pt(a) for a in pts]
    for a,b in zip(q,q[1:]):
        if a!=b: segs.append([net,l,*a,*b,w])
def via(net,*pts,big=True):   # big: 0.3/0.6(전원), 아니면 0.3/0.45
    for a in pts: x,y=pt(a); vias.append([net,round(x,4),round(y,4),.3,.6 if big else .45])
X=lambda n:N[n].x
Y=lambda n:N[n].y
def J(s): return s.split()
# ---- plan.py 에서 바꾸는 것
ZONES=[]            # L3 전원 영역 [(넷, [(x,y),...])]. 나머지는 GND
WIDE=set()          # 넓어서 스티칭 비아가 뚫어도 되는 전원 영역
PEGS=[]             # 도금 없는 구멍(커넥터 고정 핀): (x, y, 반지름)
RING=[]; KEEP1=[]   # L1 에 GND 만 두는 네모(실드 자리), 자동 배선 금지 네모
THERMAL={}          # 방열 패드 몸통 {'U2.41':(가로,세로)}: 비아는 이 안에만
CW=[.075,.1,.125,.15,.2,.25]; W={'.15':0,'.2':1,'.25':2,'.3':3,'.4':4,'.5':5}   # 폭 등급(반폭)
CLS={}; GRP={}; CLR={}   # 넷: 폭 등급, 묶음(1 아날로그, 2 전원), 간격
POWER=[]            # 전원 핀 묶음 (넷, 폭, 'U1.1 C1.1', 비아 수)
EXTRA=[]            # 따로 잇는 전원 (넷, 폭, 'D3.1 K1.1')
SPLIT={}; MANUAL=set(); AUTOGND_SKIP=set()   # 나눠 잇는 넷, 손으로 다 그린 넷, GND 비아를 손으로 넣은 패드
BOTTOM=3            # 2층 보드에서 아랫면 배선에 매기는 배수
VOID=[]             # 동박을 붓지 않는 네모(RJ45 트랜스 아래): (x0,y0,x1,y1). 보드 오른쪽 끝에 닿는 것 하나만 지원
COST=[]             # (묶음, 층 0|1, x0,y0,x1,y1, 배수): 지나가기 싫은 곳
CHECKS=[]           # 이 보드에만 있는 검사: 함수(segs, vias, pads) -> 문제 목록. route/check.py 가 부른다
SUPPLY={}           # 전원 저항 검사 {넷: (공급 핀, 전류 A)}
LOAD={}             # 전류를 쓰는 부품 {넷: {'U1': A}}. 없으면 SUPPLY 의 전류를 IC 핀에 고르게 나눈다(route/power.py 의 전류 검사)
FAST=()             # 빠른 신호 이름의 앞부분 ('SD_','CLK'): route/audit.py 가 층을 바꾸는 자리의 GND 비아를 본다
GUARD=[]            # 보호 소자 순서 [(넷, {커넥터}, {안쪽 부품}, {보호 소자})]: 보호 소자 핀을 지나지 않고 안쪽으로 가는 길이 있으면 안 된다
NEW=()              # route/add.py 가 잇는 새 부품. pour.py 는 이 부품의 실크 안에 스티칭 비아를 두지 않는다
