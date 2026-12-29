# BARAM-ECAT-H6E SoM

MCU 와 플래시·EEPROM 만 따로 뗀 모듈. 같은 EasyEDA 프로젝트 안의 새 보드 `ECAT-H6E-SOM`(회로도 `SCH-ECAT-H6E-SOM`, PCB `PCB-ECAT-H6E-SOM`)이다.
**기존 보드(SCH/PCB-ECAT-H6E)는 고치지 않는다** [사용자 조건]. 작업 전후에 `sh tools/easyeda-som/setup/check_base.sh` 로 확인한다. 바뀌는 기존 파일은 문서 목록인 `.eprj3` 하나다.

## 기본 사양

| 항목 | 내용 |
|---|---|
| MCU | HPM6E8YIGN1 (RISC-V 듀얼 코어 600 MHz, 내장 플래시 4 MB, BGA196) |
| 저장용 플래시 | W25Q128JV 16 MB (SPI7, 4선) |
| ESC EEPROM | AT24C32 |
| 클럭 | 24 MHz 크리스털 |
| 커넥터 | DF40C-80DP-0.4V(51) ×2 (0.4 mm 80핀). 신호 126, GND 28, 3.3 V 6핀 |
| 캐리어 쪽 커넥터 | DF40HC(3.0)-80DS-0.4V(51) ×2, 보드 간격 3.0 mm |
| 이더넷 / USB | 100BASE-TX PHY 2포트 신호, USB 2.0 High-Speed 1개 |
| IO | 기존 보드의 확장 헤더와 같은 GPIO 68개. 그 밖에 CAN 4채널, UART 2개, I2C 1개, 스위치·LED 용 GPIO |
| 디버그 | JTAG (커넥터, 아랫면 1.27 mm 2×5 패드) |
| 전원 | 3.3 V 하나만 공급. 코어 전원은 MCU 내장 DCDC 로 만듦. 소비 전류는 아직 재지 않음 |
| 부팅 | BOOT_MODE0·1 을 SoM 에서 풀다운. 그대로 두면 내장 플래시로 부팅 |
| 기판 | 35 × 30 mm, 6층, 1.6 mm, 부품은 한 면에만. M2 홀 4개 (간격 30.2 × 25.2 mm) |

이 표는 [README 의 SoM 절](../README.md#som-baram-h6e-som)에도 있다. 값을 바꾸면 두 곳을 함께 고친다.

## 윗면과 아랫면

왼쪽이 윗면(부품 면), 오른쪽이 아랫면이다. 캐리어에는 뒤집어 꽂으므로 꽂은 뒤에는 아랫면이 보인다.

<img src="images/som-top.png" width="400" alt="BARAM-H6E-SOM 윗면(부품 면) 3D 모습. 위아래에 80핀 커넥터 J1, J2, 가운데에 MCU, 왼쪽에 플래시와 EEPROM, 오른쪽에 크리스털"> <img src="images/som-bottom.png" width="400" alt="BARAM-H6E-SOM 아랫면 3D 모습. 가운데에 로고와 보드 이름, 사양이 인쇄되어 있고, 왼쪽 위에 방향 표시 삼각형, 오른쪽에 JTAG 패드">

EasyEDA 에서 내보낸 3D 모델과 거버로 그렸다. **`gen_images.py` 가 만드는 그림이 아니므로 부품이나 실크를 바꾸면 따로 다시 그린다.**

## 블록도

<a href="images/som-block.svg"><img src="images/som-block.svg" width="900" alt="BARAM-H6E-SOM 블록도. 가운데 HPM6E8Y 와 플래시, EEPROM, 크리스털, 왼쪽 J1 과 오른쪽 J2 를 거쳐 캐리어 보드로 나가는 신호, 아래에 JTAG 패드와 전원 흐름"></a>

## 결정 [사용자]

- 35 × 30 mm, 6층, 1.6 mm, 단면 실장. M2 구멍 4개(3 mm 단품 서포트). 외곽 모서리는 R2.4 로 구멍과 중심이 같다(링에서 외곽까지 어디서나 0.4) [사용자].
- 커넥터: SoM DF40C-80DP-0.4V(51) C294544 2개, 캐리어 DF40HC(3.0)-80DS-0.4V(51) C2858577. 보드 간격 3.0 mm 라 SoM 부품은 3.0 mm 보다 낮아야 한다.
- MCU 는 세로만 가운데, 오른쪽으로 3.2 mm. 두 커넥터의 오른쪽 끝을 MCU 오른쪽 끝에 맞춘다(커넥터 중심 x = 0.4).

## 커넥터

- 신호 126, GND 28, +3V3 6. 핀 표의 원본은 `tools/easyeda-som/conn.json`(회로도 CONN 페이지와 같다). 배선이 풀리는 배정을 골라 정했다.
- 그림: 핀맵 `docs/images/som-pinout.svg`, 블록도 `docs/images/som-block.svg`. 핀 표를 읽어 `python3 docs/images/gen_images.py` 가 만든다. **핀 배정을 바꾸면 다시 만든다.**

<a href="images/som-pinout.svg"><img src="images/som-pinout.svg" width="1000" alt="SoM 커넥터 J1, J2 와 JTAG 패드 J3 의 핀맵"></a>

- **캐리어를 만들 때:** SoM 이 뒤집혀 꽂히므로 플러그와 소켓의 핀 번호가 거울 관계일 수 있다. 소켓 풋프린트로 대응표를 확인한 뒤 그린다.
- 패드 폭: **0.20 mm 로 둔다**(라이브러리 값). Hirose DF40 자료의 권장 패턴이 0.2 ±0.02, 간격 0.4 이다. JLCPCB 표의 최소 SMD 패드는 0.25 이지만, 0.25 로 넓히면 패드 사이가 0.15 로 줄어 솔더마스크 띠(초록 최소 0.10)가 남지 않는다. JLCPCB 의 DFM 답은 주문할 때 본다.
- 180도 돌려 꽂기: 구멍은 대칭이라 맞고 커넥터는 0.8 mm 어긋난다. **구멍을 옮기거나 커넥터를 더 옮기지 않고 실크로 구분한다** [사용자: 구멍 유지, 배선에 부담 주지 않기]. SoM 아랫면의 왼쪽 위(J1 쪽) M2 구멍 옆에 채운 직각삼각형(변 2.2)이 있다 [사용자]. 나사를 끼워도 보인다. 캐리어 윗면의 같은 구석에도 같은 삼각형을 넣는다.

## 아랫면 JTAG 패드

- 1.27 mm 2×5, 부품 없음. **1·2번만 도금 구멍 0.6(패드 1.0)** 이고 나머지는 평평한 패드 0.8 이다 [사용자]. 집게 핀 끝(지름 0.9, 90도 원뿔) 두 개가 구멍에 앉아 위치와 방향이 잡힌다. 순서는 BARAM-JTAG 10핀과 같다: 1 3V3, 2 TDO, 3 TDI, 4 TCK, 5 TMS, 6 TRST, 7 DBG_RX, 8 DBG_TX, 9·10 GND.
- 포고핀 집게용(예: Adafruit 5434). 5핀 줄이 왼쪽 가장자리와 나란하고 가장자리에서 1.0~2.3 mm 안쪽이다.
- 실크는 핀마다 한 글자이고, 테두리 아래에 패드와 같은 2열 5줄로 놓는다 [사용자]: V 3V3, O TDO, I TDI, C TCK, M TMS, N TRST, R DBG_RX, T DBG_TX, G GND. 테두리의 굵은 변이 1·2번 쪽이다.
- 회로도 CONN 페이지의 부품 **J3** 이다(풋프린트 `JTAG_PAD_2x5_P1.27`, 프로젝트 라이브러리, BOM·좌표 파일에서 뺌). 처음에는 PCB 에 패드만 그렸는데, 회로도와 함께 관리되도록 부품으로 바꿨다. 확인한 것: 회로도에서 변경 가져오기를 해도 PCB 에 직접 그린 패드는 지워지지 않고 넷도 남는다. 다만 회로도의 넷 변경을 따라오지는 않는다. EasyEDA 는 아랫면 부품을 위아래로 뒤집어 놓으므로 회전 180 이다.
- SoM 만 켤 때는 1번으로 3.3 V 를 넣는다. 집게만으로는 BOOT 핀을 바꿀 수 없으므로 UART ISP 는 안 되고 JTAG 로 쓴다.

## 아랫면 실크

- 꽂았을 때 보이는 면이라 제품 라벨처럼 꾸몄다 [사용자: 뒷면처럼 보이지 않게]. 둥근 테두리 안에 로고, 보드 이름 `BARAM-H6E-SOM`, 사양 두 줄(MCU/NET), 바깥에 방향 표시 삼각형과 JTAG. 테두리와 내용은 보드 한가운데에 둔다 [사용자].
- 흰 띠와 MEM 줄은 사용자가 뺐다. 리비전 `R1.0` 은 윗면 오른쪽 아래(J2 위)에 있다. 커넥터 이름은 윗면에만 있다.
- 핀 글자는 패드 아래에, `JTAG` 는 같은 크기와 2열 배열(JT / AG)로 패드 위에 둔다 [사용자].
- `pcb/backsilk.py` 가 만든다. 덩어리 8개가 각각 EasyEDA 그림이고 테두리는 네모 선이다. 테두리 그림자(오른쪽·아래 0.7)는 따로 된 그림이라 테두리를 옮기면 함께 옮긴다. 따로 옮길 수 있지만 그림의 글자는 고칠 수 없으므로 문구는 이 파일에서 고친다.
- EasyEDA 그림은 안쪽 윤곽이 바깥과 **반대 방향**으로 돌아야 뚫린다. 같은 방향이면 화면과 거버 모두 흰색으로 메워진다.

## 배선에서 정한 것

- **비아는 부품 패드와 BGA 볼에 걸치지 않는다**(테두리끼리 0.1 이상, 커넥터 패드 0.03 이상) [사용자]. `route/check.py` 의 "패드에 걸치거나 붙은 비아" 가 0 이어야 한다.
- 동박 면의 윤곽선 굵기는 0.2 로 둔다. 0.1 로 줄이면 EasyEDA DRC 가 간격 오류를 낸다. 대신 0.2 로는 볼 K6(+3V3)과 K5(GND)의 비아가 면에서 떨어지므로, 각각 N4 와 J7 에 선으로 이었다(`route/run.py` 의 TIE).
- 차동 페어 길이차 기준은 기본값 4 mm 다(100M 이더넷). EasyEDA API 로는 페어별로 지정할 수 없다. 실제 길이차: PHY0 0.47, PHY1 1.46, USB 0.38 mm.

## JLCPCB 6층(1 oz) 기준과 설계 값 (mm, 2026-12-29 공식 페이지)

| 항목 | JLCPCB 최소 | 이 보드 |
|---|---|---|
| 선 폭 / 선–선 | 0.09 / 0.09 | 0.10 / 0.102 |
| 패드–선 | 0.10 | 0.12 이상 |
| 다른 넷 패드끼리 | 0.15 | 0.15 이상 |
| 비아 (추가 비용 없는 크기) | 0.45 / 0.20 | 0.45 / 0.20 |
| 비아 구멍–동박, 구멍끼리 | 0.2, 0.2 | 0.2, 0.2 |
| 동박–외곽 | 0.2 | 0.3 |

적층 JLC06161H-3313. L1 부품·신호, L2 GND, L3 전원, L4 느린 신호, L5 GND, L6 신호. 이더넷 0.12/0.18, USB 0.14/0.16.

## 상태 (2026-12-29)

- [x] 회로도 3페이지(MCU, DEVICES, CONN), 부품 56개. 넷 147개 설계와 일치, 기존 보드의 MCU 쪽 넷과도 일치
- [x] PCB 6층, 규칙, 외곽, 구멍, 배치, JTAG 패드, 실크
- [x] 배선·동박 면·물리 적층(JLC06161H-3313)을 PCB 에 넣음. 선 2241, 비아 472. EasyEDA DRC 0. 되읽어 따로 검사: 간격 위반 0, 끊긴 넷 0, 패드에 걸친 비아 0. 거버로 대조: 넷 147개 끊김·단락 0
- [ ] **첫 보드에서 VDD_SOC 전압과 온도를 잰다.** L3 구역의 좁은 목에 전류가 몰린다(1 A 로 계산하면 2.2 A/mm, 10도 상승 기준은 0.65). 전압 강하는 26 mV. 기존 보드도 같은 모양의 목이 있다. +3V3 는 1 A 에서 16 mV 강하, 한 곳이 0.95 A/mm
- [x] 임피던스 계산(`route/zdiff.py`, 2차원 전기장 계산, JLC 가 공개한 적층·구리·솔더마스크·식각 값): 이더넷 0.12/0.18 = **99.7 Ω**(목표 100), USB 0.14/0.16 = **91.6 Ω**(목표 90). 공식 검산 차이 0.7% 이내. 선 폭이 ±0.02 바뀌면 이더넷 91.6~108.8, USB 84.4~99.7. 처음 폭 0.11 은 단면을 직사각형으로 계산한 값이라(사다리꼴로는 104.1) 0.12 로 넓혔다 [사용자]. 중심 간격은 그대로다. 페어 아래 GND(L2)가 비는 곳은 합쳐서 0.4 mm 이하. JLC 계산기 화면의 값과 직접 대조한 것은 아니다
- [x] 생산 파일: `hardware/production/BARAM-H6E-SOM/` 의 거버·BOM·CPL. 부품 15종 56개(모두 윗면), 구멍 6, 비아 472. 발주용 거버로 끊김·단락 0. **PCB 를 고치면 다시 뽑는다**. JTAG 패드를 J3 부품으로 바꾼 뒤 다시 뽑아 비교했더니 내용이 같았다
- [x] JLCPCB 견적(2026-12-29, 사용자가 받은 2장 견적, 배송·세금 제외): **이코노미 $125.58** = PCB 48.70(ENIG 16.70 포함) + 조립 76.88(부품 42.15). 같은 조건의 Standard 는 $155.77. 초록 + ENIG. 패드 안에 있는 비아가 없어 비아 메움(POFV)은 꼭 필요하지 않다
- [ ] 미확인: 주문 화면의 적층 이름(JLC06161H-3313), 집게로 3.3 V 를 줄 때 디버거 전류
- 알려진 것: L4 에 어디에도 닿지 않는 GND 동박 조각이 하나 있다(2.1 mm², BGA 오른쪽 위). DRC 는 통과한다. 윗면에서는 U11 실크 선이 JTAG 2번 구멍의 레지스트 열림에 0.09 걸친다(제조사가 잘라 낸다)

## 도구 (`tools/easyeda-som/`)

1. 회로도: `python3 run.py -q` → `build/<PAGE>.js` 실행 → `python3 js.py nets.js` → `build/js/nets.js` 실행 → `python3 check_netlist.py`
2. PCB: `python3 js.py pcb/import.js` → `build/js/pcb_import.js` 실행 → `python3 pcb/place.py` → `build/pcb_apply.js` 실행. 규칙은 `pcb/rules.js`, 검사는 `pcb/drc.js`
3. 배선 다시 넣기: `route/topcb.py` → `route/smooth.py` → `route/pour.py` → `route/check.py build/routes_final.json` → `build/route_apply.js`, `build/route_pour.js` 실행 → `build/js/route_export.js` 실행 → `route/readback.py`, `poured.py`, `power.py`. 적층은 `pcb/stackup.py`(파일을 고친다). 폭처럼 일부만 바꿀 때는 `build/routes_final.json` 을 고치고 `pour.py` 대신 `route/apply.py` 를 쓴 뒤 `build/js/route_repour.js` 로 동박을 다시 채운다
4. 핀 배정부터 다시 풀기: `route/go.sh <시드...>` → 고른 결과를 `python3 setup/set_conn.py build/route/<시드>/Vs<시드>.txt.json` 으로 핀 표에 반영
5. 생산 파일: `python3 js.py pcb/production.js` → `build/js/pcb_production.js` 실행 → `python3 pcb/production.py`
