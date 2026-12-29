# BARAM-H6E-MINI (SoM 최소 캐리어)

BARAM-H6E-SOM 을 꽂아 쓰는 작은 보드다. 이름은 MINI 로 정했다 [사용자]. EasyEDA 에서는 같은 프로젝트의 `ECAT-H6E-MINI`(회로도 `SCH-ECAT-H6E-MINI`, PCB `PCB-ECAT-H6E-MINI`)이고, 도구는 `tools/easyeda-mini/` 이다. 기존 보드와 SoM 의 회로도·PCB 는 고치지 않는다(`sh tools/easyeda-mini/setup/check_base.sh` 로 확인).

## 상태 (2026-12-29)

- [x] 배치도 확정 [사용자], 회로도 4장(SOM, POWER, ETHERCAT, DEVICES), 부품 55개, 넷 80개
- [x] 부품 배치와 실크. 실크는 사용자가 정리했으므로 `pcb/layout.py` 의 글자 자리보다 **보드에 있는 것이 우선**이다(2026-12-29 에 원본을 보드와 같게 맞췄다). CAN 단자의 H, L, G 는 가로 화면에서 바로 읽히는 방향이다 [사용자]
- [x] EXT-L 에 SPI5 추가 [사용자]
- [x] 유저 버튼(BTN)과 유저 LED(U0, U1) 추가 [사용자]. 자리와 글자도 사용자가 정했다
- [x] 2층 배선과 GND 동박. DRC 0, 끊긴 넷 0(부은 동박 기준), 회로도와 넷 80개 같음
- [x] 생산 파일: `hardware/production/BARAM-H6E-MINI/`(거버, BOM, CPL). **PCB 를 고치면 다시 뽑는다**
- [x] JLCPCB 견적: 이코노미 **$95.38** (아래 "생산 파일")
- [ ] SoM 소비 전류 확인

<a href="images/mini-block.svg"><img src="images/mini-block.svg" width="900" alt="BARAM-H6E-MINI 블록도. 가운데 SoM, 왼쪽에 CAN1 단자와 트랜시버, USB-C, JTAG, 버튼, 오른쪽에 RJ45 두 개와 LED, 위아래에 1×14 확장 헤더, 맨 아래에 전원 흐름"></a>

기본 사양 표는 [README 의 MINI 절](../README.md#캐리어-baram-h6e-mini)에 있다. 값을 바꾸면 함께 고친다. 그림은 `python3 docs/images/gen_images.py` 가 `pages/som.py` 의 핀 표를 읽어 만든다. **핀을 바꾸면 다시 만든다.**

## 윗면과 아랫면

<img src="images/mini-top.png" width="900" alt="BARAM-H6E-MINI 윗면 3D 모습. 왼쪽 위에 BTN 버튼, 그 아래로 CAN, U0·U1 LED, USB-C, 가운데 SoM 소켓 J1, J2, 오른쪽 RJ45 두 개, 오른쪽 아래에 RESET·BOOT 버튼과 PWR·RUN·ERR LED">

<img src="images/mini-bottom.png" width="900" alt="BARAM-H6E-MINI 아랫면 3D 모습. 위아래 확장 헤더와 JTAG 의 핀 이름이 인쇄되어 있고 부품은 없음">

## SoM 을 꽂은 모습

<img src="images/mini-som-3d.png" width="760" alt="BARAM-H6E-MINI 에 BARAM-H6E-SOM 을 꽂은 3D 모습. 왼쪽 CAN 나사 단자와 USB-C, 가운데 SoM, 오른쪽 RJ45 두 개, 위아래 1×14 확장 헤더">

<img src="images/mini-som-open.png" width="760" alt="SoM 을 꽂기 전 3D 모습. SoM 을 덮개처럼 세워 부품 면의 MCU 와 커넥터 J1, J2 가 보이고, 아래 MINI 에 짝이 되는 소켓 두 개가 있음">

<img src="images/mini-som-side.png" width="900" alt="앞에서 본 결합 치수. 보드 간격 3.0 mm, MINI 기판에서 SoM 윗면까지 4.6 mm, SoM 플래시와 MINI 기판 사이 0.9 mm">

- 보드 간격 3.0, MINI 기판에서 SoM 윗면까지 4.6, SoM 에서 가장 높은 부품(플래시 2.07)과 MINI 기판 사이 0.9, SoM 옆면에서 RJ45 까지 4.0 mm 다. EasyEDA 부품 모델로 잰 값이고 실물로는 아직 확인하지 않았다.
- EasyEDA 에서 내보낸 두 보드의 3D 모델(부품)에 생산용 거버(기판 겉면)를 입혀 그렸다. M2 서포트와 나사는 없다. 모델의 EasyEDA 로고는 빼고 MCU 는 검게 바꿨다. 윗면·아랫면 그림도 같은 방법으로 그렸다. **`gen_images.py` 가 만드는 그림이 아니므로 배치나 실크를 바꾸면 따로 다시 그린다.**

## 구성

- 79.6 × 48.5 mm, 2층, 부품은 윗면에만. 네 모서리 M3(구멍 3.2, 안쪽 3). SoM 고정용 M2 구멍 4개(2.2, 간격 30.2 × 25.2).
- EtherCAT 2포트, USB-C(전원 겸용), CAN 1채널(CAN1, 120R 스위치), JTAG 10핀, 버튼 3개(RESET, BOOT, BTN), LED 5개(PWR·RUN·U0·U1 녹색, ERR 빨강), 1×14 확장 헤더 두 줄(줄 사이 45.72 = 18칸).
- 두 보드가 마주 보는 면 사이가 3.0 mm 다. SoM 부품이 이 틈에 들어오므로 **SoM 이 덮는 자리에는 부품을 두지 않는다**(배선만).
- 소켓 C2858577 을 0도로 놓으면 SoM 의 n번 핀과 소켓의 n번 핀이 만난다(풋프린트 좌표로 확인). 넷은 `tools/easyeda-som/conn.json` 을 그대로 읽는다.
- 회로와 부품 번호는 기존 보드와 같다. 풀업·스트랩·부트 저항은 SoM 에 있어 넣지 않았다.
- 유저 버튼과 유저 LED 는 통합 보드와 같은 회로·번호·넷이다: SW9 `BTN_USER`(PA09, J1-72, 10k 풀업 R46, 누르면 LOW), LED4 `LED_USER0`(PD30, J2-34), LED5 `LED_USER1`(PD31, J2-20), 저항 R44·R45 1k. 풀업은 SoM 에 없어 MINI 에 둔다. LED 는 부품 종류가 늘지 않게 이미 쓰는 녹색 0603 으로 했다(통합 보드는 노란색).
- 5 V 는 USB → PTC → +5V 로 바로 이어진다. 기존 보드의 역전류 차단(LM66100)이 없으므로 **확장 헤더의 5V 는 출력으로만 쓴다**. USB 를 꽂은 채 헤더에 5 V 를 넣지 않는다.
- 녹색 LED(C965804, 0603)는 Extended 라 종류 비용 $3.07 이 붙는다. 0603 녹색은 Basic 에 없다.
- 방향 표시 삼각형은 SoM 과 같은 구석(J1 왼쪽)에 있다.

## 확장 헤더

1번이 왼쪽이다. 바텀 실크에는 P 를 뺀 핀 이름을 쓴다. 헤더 이름은 탑과 바텀 실크 모두 EXT-R, EXT-L 이다 [사용자]. 탑은 보드 이름과 떨어지도록 JTAG·CAN·USB 와 같은 크기 1.2 로 했다.

<a href="images/mini-pinout.svg"><img src="images/mini-pinout.svg" width="1000" alt="BARAM-H6E-MINI R1.0 핀맵. 위에 EXT-R 과 JTAG, 아래에 EXT-L, 왼쪽에 유저 버튼, CAN1 단자, 유저 LED, USB-C, 오른쪽에 RJ45 두 개, 가운데에 SoM 자리"></a>

| 핀 | EXT-R (위, CN11) | EXT-L (아래, CN10) |
| --- | --- | --- |
| 1 | 5V | 5V |
| 2 | 3V3 | 3V3 |
| 3 | GND | GND |
| 4 | PC22 LCD RST | PF13 ADC |
| 5 | PC13 SPI1 MOSI | PF00 UART8 TX |
| 6 | PC11 SPI1 CS | PF01 UART8 RX |
| 7 | PC12 SPI1 MISO | PF06 SPI5 MISO / ADC |
| 8 | PB08 LCD BL(PWM) | PF07 SPI5 MOSI / ADC |
| 9 | PC10 SPI1 SCLK | PF05 SPI5 CS / ADC |
| 10 | PC02 LCD DC | PF04 SPI5 SCLK / ADC |
| 11 | PB07 PWM | PF14 ADC |
| 12 | PB03 PWM | PF19 ADC |
| 13 | PB25 UART14 RX | PF28 I2C5 SDA |
| 14 | PB24 UART14 TX | PF29 I2C5 SCL |

SPI5 를 넣으면서 PF02(ADC)와 PE04(PWM)를 뺐고, 선이 덜 엇갈리게 UART, SPI, ADC, I2C 순서로 다시 묶었다. SPI 를 쓰지 않으면 6~10번 핀 가운데 SPI5 네 핀은 ADC 로 쓴다.

핀 간격은 2.54 이고 두 줄 사이는 45.72(18칸)라 만능기판에 그대로 맞는다. 브레드보드 하나보다는 폭이 넓다.

## 배선

- 신호·전원 선 약 2140 mm 가운데 아랫면은 247 mm(12 %)다. 아랫면 GND 는 끊김 없이 한 덩어리(2918 mm²)다.
- 비아 404개는 모두 구멍 0.3 이다(지름 0.45, 전원 일부 0.6). 2층 견적의 기본 옵션이라 추가 비용이 없다.
- 이더넷 쌍은 폭 0.28 / 간격 0.20, USB 쌍은 0.42 / 0.20. 모두 윗면으로만 가고 바로 아래 아랫면에는 다른 선이 없다.
- RJ45 트랜스 아래(x ≥ 24.5, |y| ≤ 18.1)는 두 층 모두 GND 를 붓지 않는다.
- SoM 위쪽 커넥터(J1)로 가는 3.3 V 는 J2 핀 앞의 가는 선을 거치지 않고 DC-DC 출력의 굵은 선에서 바로 뺀다.
- 전류 검사는 SoM 0.8 A, USB 1.1 A 로 **어림한 값**이다. 한도(10도 상승)에 가장 가까운 곳은 USB 커넥터 VBUS 핀 바로 앞(96 %)이다. SoM 실측 뒤 `route/plan.py` 의 `LOAD` 를 고쳐 다시 본다.
- 나중에 부품을 더할 때는 전체를 다시 배선하지 않는다: `plan.py` 의 `NEW`(새 부품)와 `added()`(손배선)를 적고 `route_export.js` invoke → `readback.py` → `add.py` → `check.py` → `pour.py 4 keep` → `route_dry.js` 로 바뀔 것만 확인한 뒤 적용한다. 기존 선은 그대로 두고, GND 스티칭 비아는 새 선·글자·새 부품에 걸리는 것만 옮긴다.
- 유저 버튼 신호는 J1 안쪽 통로 가운데로 들어간다. 이때 `BOOT_MODE0` 비아 하나를 0.08 내렸다.
- 처음부터 할 때의 순서: `route/plan.py` → `run.py 16 34` → `pick.py` → `tidy.py` → `pour.py 4` → `check.py build/routes_final.json` → `build/route_apply.js`, `route_pour.js`, `js/route_export.js`, `js/pcb_drc.js` invoke → `readback.py` → `check.py build/routes_board.json`, `poured.py`, `power.py`, `audit.py`. 선만 보는 `check.py` 로는 동박이 갈라진 것을 알 수 없으므로 `poured.py`, `power.py` 를 꼭 돌린다.

## 생산 파일

- 뽑는 법: `build/js/pcb_production.js` invoke → `python3 pcb/production.py` → `python3 pcb/gerber_check.py <거버 zip> <그림 폴더>`.
- 거버를 따로 그려 확인한 것(2026-12-29): 외곽 79.60 × 48.50, 비아 404개가 보드와 같음, 넷 80개 끊김·단락 없음, BOM 29종 55개 = 좌표 55개.
- 주문 옵션: 2층, 1.6 mm, 1 oz, 비아 0.3/(0.4/0.45), Via Covering 은 Tented. 조립은 윗면만(Economic).
- **견적(2026-12-29, 사용자가 받은 화면, 배송·세금 제외): $95.38** = 기판 19.00(기본 2.00 + ENIG 17.00) + 이코노미 조립 76.38(부품 20.94, Extended 종류 비용 37.08, 셋업 8.24, 손납땜 3.61 + 1.95, 나머지 4.56). 부품 값으로 보아 조립 2장이다. **유저 버튼·LED 를 넣기 전의 견적**이다. 넣은 뒤에도 부품 종류는 29종 그대로라 종류 비용은 늘지 않는다.
- 비아 크기, 비아 덮기, 구멍 밀도(12만 개/m²)로 붙은 추가 비용은 없다.
- Extended 종류 비용은 SMD 12종에만 붙었다(12 × 3.09). 스루홀 3종(RJ45, CAN 단자, 확장 헤더)에는 붙지 않고 손납땜 비용만 든다. `cost.py` 의 어림은 15종으로 세어 조금 높게 나온다.
- 표면 처리는 ENIG + 초록. SoM 소켓 핀 간격이 0.4 라 HASL 보다 낫다.
