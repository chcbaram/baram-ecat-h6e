# EasyEDA Pro 회로도 생성 도구

EasyEDA Pro 4.1.140 공식 MCP(`easyeda-pro`)로 회로도를 그린다. 핸드오프 8장의 게이트웨이 확장은 필요 없다.

## 순서

1. `pages/<page>.py` 에서 좌표로 회로를 기술한다 (`sch.py` 의 Page/Comp).
2. `python3 run.py [page...]` — 좌표만으로 넷리스트를 계산해 쇼트, 끊긴 선, 떠 있는 핀, 중복 번호, GND 높이를 검사하고 `build/<PAGE>.js` 를 만든다.
3. MCP `open {path: .../BARAM-ECAT-H6E.eprj3, headless:false}` → `invoke {session, codeFile: build/<PAGE>.js, timeout:115000}`.
   **바뀐 것만 고친다**: 번호와 LCSC 번호가 같은 부품은 남기고(PCB 위치·Lock 유지), 위치만 다르면 옮긴다. 선·포트·글자는 바뀐 경우에만 다시 그린다.
   먼저 `build/<PAGE>.dry.js` 를 invoke 하면 무엇이 바뀔지만 알려 준다. 예상 밖의 항목이 나오면 사용자가 EasyEDA 에서 직접 고친 것이니 `pages/*.py` 에 먼저 반영한다(그냥 실행하면 설계대로 되돌아간다).
   새 부품은 다른 번호가 밀리지 않게 번호를 직접 적는다(예: `'SW9'`, `'R46'`).
4. `nets.js` 를 invoke 한 뒤 `python3 check_netlist.py` 로 설계·핸드오프 6장과 대조한다.

## 확인된 API 동작

- 좌표 단위 10 mil, Y 위쪽이 +. A3 안쪽 x 10–1645, y 10–1160. 표제란 x 943–1645, y 10–190.
- 회전은 반시계 방향. 2핀 부품은 0° 에서 1번이 왼쪽이므로 1번을 위로 하려면 270°. LED 는 애노드를 위로 하려면 90°.
- `openDocument` 직후 활성 문서가 바뀌지 않았을 수 있다. `activateDocument` + `waitForDocumentReady` 뒤 현재 문서 uuid 를 확인하고 그린다 (확인 없이 그리면 다른 페이지에 그려진다).
- NC 는 저장 후 `sch_SourcePin.setNoConnect` 로만 적용된다.
- 포트는 `createNetPort('IN', net, x, y, rot)`: 왼쪽용 rot 0, 오른쪽용 rot 180. 앵커가 핀 위치.
- `.esch2` 를 직접 고칠 때는 세션을 닫고 한다. 수정 후 `format.validate`.
- 넷리스트 대조: `nets.js` 를 invoke → `python3 check_netlist.py`.
- MCU 심볼은 `setup/mcu_units.py` 로 4개 유닛으로 나눴다 (1 전원, 2 시스템/PA, 3 PF/PC, 4 PC/PB/PD/PE/PF). 이미 적용됨. 원본 심볼에만 동작하므로 다시 실행하지 말 것.
- `setup/sheet.py` 는 도면 틀 `BARAM_A3_2` 를 각 페이지에 넣은 스크립트 (적용됨).
- NC 가 켜진 핀에는 선을 만들 수 없다. 핀 용도를 바꿔 다시 그릴 때는 NC 를 먼저 끈다 (`draw.tpl.js` 가 U1 에 대해 처리).

## PCB (`pcb/`)

1. 회로도가 바뀌면 `pcb/import.js` 를 invoke — `importChanges` 로 부품/넷을 가져오고 `build/pcb_parts.json` 을 쓴다. 놓인 부품 위치는 유지된다.
2. `python3 pcb/place.py` — 겹침·외곽·구멍·글자 검사, 미리보기 `build/place.png`, `build/pcb_apply.js` 생성. **문제 0 이 될 때까지 고친다.**
3. `build/pcb_apply.js` 를 invoke — 부품, 외곽, 구멍, 실크, 로고를 적용하고 저장한다. 잠긴 부품(`locked`)과 사용자가 옮긴 부품(`userMoved`: 마지막 적용 위치와 다른 것)은 건드리지 않고 결과에 알려 준다. 그 부품은 `place.py` 좌표를 실제 위치로 맞춘다.
   실크·표·선·구멍·외곽·로고도 바뀐 항목만 지우고 만든다. 사용자가 옮기거나 지운 실크는 `userSilk` 로 알려 주고 다시 만들지 않는다. 이때는 `place.py` 를 보드에 맞춘 뒤 `build/place.json` 을 `build/pcb_applied.json` 으로 복사하고 나서 다음 변경을 한다.
4. `python3 pcb/verify.py` (좌표·패드·넷 대조), `pcb/drc.js` invoke → `python3 pcb/drc.py` (DRC 요약).

- `python3 pcb/ratline.py` — 신호 넷의 결선 교차 수와 길이. 배치를 바꿀 때 전후를 비교한다. `assign` 을 붙이면 확장 헤더 IO 배정을 다시 계산한다(결과는 `docs/changes.md` 표에 옮겨야 반영된다).
- `place.py` 의 좌표는 핸드오프와 같은 세로 방향 mm 이고, `out()` 이 가로 방향 mil 로 바꾼다(반시계 90°). 가로 화면에서 바로 읽히는 글자는 rot 270.
- PCB API 단위는 mil, 원점은 보드 왼쪽 위, 아래쪽이 음수. 화면 표시 단위(mm)와 관계없다.
- 바텀 실크(레이어 4) 글자는 EasyEDA 가 자동으로 뒤집는다. `mirror` 를 켜면 두 번 뒤집혀 거꾸로 나온다.
- 2D/3D 미리보기 탭이 활성이면 PCB API 가 null 을 돌려준다. PCB 를 먼저 `activateDocument` 한다.

## 배선 (`route/`)

보드 데이터를 내보내 이 컴퓨터에서 배선하고 검사한 뒤, 바뀐 선·비아만 PCB 에 넣는다. 좌표는 가로 화면 mm(왼쪽 위 원점, 아래 +y), 저장 파일은 mil.

1. `route/export.js` invoke → `build/route_board.json` (읽기만 한다). 부품을 옮겼으면 먼저 다시 내보낸다.
2. `route/zones.py` 내층 전원 구역, `route/manual.py` 손으로 정한 배선(이더넷·USB 페어, DCDC, 전원, 크리스털, GND 볼 묶음). `python3 route/pre.py` 로 고정 동박 `build/route_pre.json` 을 만든다.
3. `clang++ -O3 -march=native -std=c++17 route/pf.cpp -o build/pf2`
4. `python3 route/search.py route/result/pf.json route/result/nets.json <출력 접두어> 60 9` — 이전 결과를 이어받아 여러 시드로 나머지를 배선하고, `check.py`(간격·연결)와 `planes.py`(내층 면 끊김)를 통과한 것만 `통과` 에 적는다. `pf.py` 의 `KEEP` 은 내층 전원 길을 위한 비아 금지 구역이다.
5. `python3 route/pour.py <접두어N>R.json build/route_final.json` (GND 스티칭 비아 추가, `build/route_pour.js` 생성) → `python3 route/tidy.py build/route_final.json build/route_final.json` (삐뚤한 짧은 선을 0/45/90° 로 정리하고, 선이 패드 중심으로 곧게 들어가게 맞추고, 패드 안에 남은 토막을 지운다. 이더넷·USB0 페어는 나란한 구간을 옮기지 않고 끝만 고친다. BGA 볼과 짧은 변 1.2 mm 이상 큰 패드는 중심 맞춤에서 제외) → `check.py`, `planes.py` 로 다시 확인.
6. `python3 route/mkapply.py build/route_final.json` → `build/route_dry.js` invoke 로 미리 보고 `build/route_apply.js` invoke. `userOwn` 은 사용자가 직접 그린 선·비아 수이고 건드리지 않는다. `gone` 은 우리가 넣은 것 중 사용자가 지우거나 옮긴 수다. **0 이 아니면 그 부분을 먼저 `manual.py` 에 반영한다.**
7. `build/route_pour.js` invoke(동박 면 다시 채움, 이름이 같은 면만 바꾼다) → `pcb/drc.js`.

- 회로도를 다시 그린 페이지는 이름 없는 넷(`$5N…`)의 번호가 바뀐다. PCB 선은 가져올 때 따라 바뀌지만 `build/route_applied.json` 과 `route/result/nets.json` 의 이름은 직접 고친다(`manual.py` 는 부품 핀으로 찾는다).
- EasyEDA 가 일직선 선을 합쳐 저장하므로 `route_dry.js` 의 `del`·`add` 가 실제 변경보다 많게 나올 수 있다(모양은 같다).
- 넷 몇 개만 바꿀 때: 바뀐 넷의 유닛을 `pf.json` 에서 빼고 `search.py` 로 푼 뒤, `route/least.py <새 pf.json> <접두어>warm.txt <출력>` 으로 나머지 넷을 이전 경로로 되돌린다. `route/least_search.py` 는 바뀌는 넷과 늘어나는 비아를 더 줄여 본다.
- `route/result/` 에 지금 PCB 에 들어간 배선이 있다: `final.json`(전체, PCB 에서 다시 읽은 것), `pf.json`·`nets.json`(이어받기용).
- `python3 route/draw.py <배선.json> <그림.png> [x0 y0 x1 y1] [배율]`, 실제로 채워진 면은 `python3 route/poured.py <그림.png> <층> x0 y0 x1 y1 배율`.
- 동박 면의 최소 폭은 0.2 mm 로 고정이다(API 의 선폭 값은 무시되고, 문서 원본 쓰기도 거부된다). 0.8 mm 피치 비아 사이(0.146)는 채워지지 않으므로 비아를 비워서 길을 만든다.
- 규칙 표에서 페어마다 다른 차동 규칙을 고르는 것은 API 로 안 된다. 규칙 창에서 직접 고른다.
- 프리미티브 ID 는 문서를 다시 열면 바뀐다. 이전 실크를 지울 때는 내용과 좌표로 찾는다.
- 화면의 노란 X 는 마지막 DRC 표시다. 부품을 옮긴 뒤에는 DRC 를 다시 돌려야 맞는 위치로 바뀐다.
- 화면 단위를 mm 로 쓰면 관통 원형/타원 패드의 첫 치수만 mm 값으로 잘못 읽힌다(저장된 패드는 정상). `import.js` 가 보정한다.
- 다각형 SMD 패드는 `getState_Hole()` 이 0.36 mm 구멍을 돌려주지만 저장 파일의 구멍은 0 이다(드릴 없음).
- 층수와 DRC: `pcb/rules_4l.js` → `pcb/rules_net.js` 순서로 invoke. `getCurrentRuleConfiguration()` 의 `config` 를 고쳐 `overwriteCurrentRuleConfiguration(config)` 로 넣는다(프리셋 목록의 형식과 다르다). 규칙 이름은 사용자 지정으로 바뀐다.
- 회로도 페이지의 선을 다시 그리면 이름 없는 넷(`$1N…`)의 번호가 바뀌어 넷별 규칙이 빠진다. `pcb/import.js` 뒤에는 `pcb/rules_net.js` 를 다시 실행한다(부품 핀으로 넷을 찾는다).

## 생산 파일

1. PCB 탭을 활성으로 두고 `pcb/production.js` 를 invoke (원본을 `build/prod/` 에 저장).
2. `python3 pcb/production.py build/prod` → `hardware/production/BARAM-ECAT-H6E/` 에 거버 zip, BOM, CPL(좌표).

EasyEDA v4.1.140 은 비아 구멍을 `Drill_PTH_Through.DRL` 과 `Drill_PTH_Through_Via.DRL` 에 두 번 넣는다. `production.py` 가 앞 파일을 부품 구멍만 있는 것으로 바꾸고, 두 파일의 합이 원본과 같은지 확인한다.
