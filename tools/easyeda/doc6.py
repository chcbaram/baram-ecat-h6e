"""핸드오프 6장과 docs/changes.md 에서 핀 이름 -> 신호 이름, NC 목록을 읽는다."""
import re,os
_R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_m=open(_R+'/docs/ethercat-devboard-handoff-v2.md').read(); _s=_m[_m.index('## 6. 핀 배정'):_m.index('## 7. ')]
SIG={};BALL={}
for l in _s.splitlines():
    c=[x.strip() for x in l.strip().strip('|').split('|')]
    for i in range(1,len(c)-1):
        if re.fullmatch(r'P[A-F]\d\d',c[i]) and re.fullmatch(r'[A-P]\d{1,2}',c[i+1]): SIG[c[i]]=c[i-1].split(' ')[0]; BALL[c[i]]=c[i+1]
SPARE=dict(re.findall(r'(P[A-F]\d\d)\(([A-P]\d+)\)',_s))
for k in('USB0_DP','USB0_DN','USB0_VBUS','XTALI','XTALO','RSTN','WKUP'): SIG[k]=k
# 이후 변경(docs/changes.md)의 확장 핀 표가 6-2, 6-3 을 모두 대신한다
_new={}
for l in open(_R+'/docs/changes.md').read().splitlines():
    c=[x.strip() for x in l.strip().strip('|').split('|')]
    if len(c)>3 and re.fullmatch(r'EXT_[LR]\d\d',c[0]):
        if c[1] in SPARE: assert SPARE.pop(c[1])==c[2],c
        else: assert BALL[c[1]]==c[2] and SIG[c[1]].startswith('EXT_'),c
        assert c[1] not in _new and c[0] not in _new.values(),c; _new[c[1]]=c[0]; BALL[c[1]]=c[2]
assert len(_new)==68 and all(p in _new for p,n in SIG.items() if n.startswith('EXT_')); SIG.update(_new)
# 그 밖에 남는 핀에서 새로 쓰는 신호: '| 추가 신호 | 이름 | 핀 | 볼 |' 형식
for l in open(_R+'/docs/changes.md').read().splitlines():
    c=[x.strip() for x in l.strip().strip('|').split('|')]
    if len(c)>3 and c[0]=='추가 신호' and re.fullmatch(r'P[A-F]\d\d',c[2]): assert SPARE.pop(c[2])==c[3],c; SIG[c[2]]=c[1]; BALL[c[2]]=c[3]
assert len(SPARE)==17 and not set(SPARE)&set(SIG),(len(SPARE),set(SPARE)&set(SIG))
