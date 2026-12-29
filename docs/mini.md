# BARAM-H6E-MINI (SoM 최소 캐리어)

BARAM-H6E-SOM 을 꽂아 쓰는 작은 보드다. 이름은 MINI 로 정했다 [사용자]. EasyEDA 에서는 같은 프로젝트의 `ECAT-H6E-MINI`(회로도 `SCH-ECAT-H6E-MINI`, PCB `PCB-ECAT-H6E-MINI`)이고, 도구는 `tools/easyeda-mini/` 이다. 기존 보드와 SoM 의 회로도·PCB 는 고치지 않는다(`sh tools/easyeda-mini/setup/check_base.sh` 로 확인).

## 상태 (2026-12-29)

- [x] 배치도 확정 [사용자], 회로도 4장(SOM, POWER, ETHERCAT, DEVICES), 부품 49개, 넷 75개
- [x] 부품 배치와 실크. 실크는 사용자가 정리했으므로 `pcb/layout.py` 의 글자 자리보다 **보드에 있는 것이 우선**이다. CAN 단자의 H, L, G 는 가로 화면에서 바로 읽히는 방향이다 [사용자]
- [x] EXT-L 에 SPI5 추가 [사용자]
- [x] 2층 배선과 GND 동박. DRC 0, 끊긴 넷 0(부은 동박 기준), 회로도와 넷 75개 같음
- [x] 생산 파일: `hardware/production/BARAM-H6E-MINI/`(거버, BOM, CPL). **PCB 를 고치면 다시 뽑는다**
- [x] JLCPCB 견적: 이코노미 **$95.38** (아래 "생산 파일")
- [ ] SoM 소비 전류 확인

<a href="images/mini-block.svg"><img src="images/mini-block.svg" width="900" alt="BARAM-H6E-MINI 블록도. 가운데 SoM, 왼쪽에 CAN1 단자와 트랜시버, USB-C, JTAG, 버튼, 오른쪽에 RJ45 두 개와 LED, 위아래에 1×14 확장 헤더, 맨 아래에 전원 흐름"></a>

기본 사양 표는 [README 의 MINI 절](../README.md#캐리어-baram-h6e-mini)에 있다. 값을 바꾸면 함께 고친다. 그림은 `python3 docs/images/gen_images.py` 가 `pages/som.py` 의 핀 표를 읽어 만든다. **핀을 바꾸면 다시 만든다.**

## 구성

- 79.6 × 48.5 mm, 2층, 부품은 윗면에만. 네 모서리 M3(구멍 3.2, 안쪽 3). SoM 고정용 M2 구멍 4개(2.2, 간격 30.2 × 25.2).
- EtherCAT 2포트, USB-C(전원 겸용), CAN 1채널(CAN1, 120R 스위치), JTAG 10핀, RESET·BOOT 버튼, LED 3개(PWR·RUN 녹색, ERR 빨강), 1×14 확장 헤더 두 줄(줄 사이 45.72 = 18칸).
- 두 보드가 마주 보는 면 사이가 3.0 mm 다. SoM 부품이 이 틈에 들어오므로 **SoM 이 덮는 자리에는 부품을 두지 않는다**(배선만).
- 소켓 C2858577 을 0도로 놓으면 SoM 의 n번 핀과 소켓의 n번 핀이 만난다(풋프린트 좌표로 확인). 넷은 `tools/easyeda-som/conn.json` 을 그대로 읽는다.
- 회로와 부품 번호는 기존 보드와 같다. 풀업·스트랩·부트 저항은 SoM 에 있어 넣지 않았다.
- 5 V 는 USB → PTC → +5V 로 바로 이어진다. 기존 보드의 역전류 차단(LM66100)이 없으므로 **확장 헤더의 5V 는 출력으로만 쓴다**. USB 를 꽂은 채 헤더에 5 V 를 넣지 않는다.
- 녹색 LED(C965804, 0603)는 Extended 라 종류 비용 $3.07 이 붙는다. 0603 녹색은 Basic 에 없다.
- 방향 표시 삼각형은 SoM 과 같은 구석(J1 왼쪽)에 있다.

## 확장 헤더

1번이 왼쪽이다. 바텀 실크에는 P 를 뺀 핀 이름을 쓴다.

<a href="images/mini-pinout.svg"><img src="images/mini-pinout.svg" width="1000" alt="BARAM-H6E-MINI R1.0 핀맵. 위에 EXT-R 과 JTAG, 아래에 EXT-L, 왼쪽에 CAN1 단자와 USB-C, 오른쪽에 RJ45 두 개, 가운데에 SoM 자리"></a>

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

- 신호·전원 선 약 2020 mm 가운데 아랫면은 225 mm(11 %)다. 아랫면 GND 는 끊김 없이 한 덩어리(2918 mm²)다.
- 비아 400개는 모두 구멍 0.3 이다(지름 0.45, 전원 일부 0.6). 2층 견적의 기본 옵션이라 추가 비용이 없다.
- 이더넷 쌍은 폭 0.28 / 간격 0.20, USB 쌍은 0.42 / 0.20. 모두 윗면으로만 가고 바로 아래 아랫면에는 다른 선이 없다.
- RJ45 트랜스 아래(x ≥ 24.5, |y| ≤ 18.1)는 두 층 모두 GND 를 붓지 않는다.
- SoM 위쪽 커넥터(J1)로 가는 3.3 V 는 J2 핀 앞의 가는 선을 거치지 않고 DC-DC 출력의 굵은 선에서 바로 뺀다.
- 전류 검사는 SoM 0.8 A, USB 1.1 A 로 **어림한 값**이다. 한도(10도 상승)에 가장 가까운 곳은 USB 커넥터 VBUS 핀 바로 앞(96 %)이다. SoM 실측 뒤 `route/plan.py` 의 `LOAD` 를 고쳐 다시 본다.
- 순서: `route/plan.py` → `run.py 16 34` → `pick.py` → `tidy.py` → `pour.py 4` → `check.py build/routes_final.json` → `build/route_apply.js`, `route_pour.js`, `js/route_export.js`, `js/pcb_drc.js` invoke → `readback.py` → `check.py build/routes_board.json`, `poured.py`, `power.py`, `audit.py`. 선만 보는 `check.py` 로는 동박이 갈라진 것을 알 수 없으므로 `poured.py`, `power.py` 를 꼭 돌린다.

## 생산 파일

- 뽑는 법: `build/js/pcb_production.js` invoke → `python3 pcb/production.py` → `python3 pcb/gerber_check.py <거버 zip> <그림 폴더>`.
- 거버를 따로 그려 확인한 것(2026-12-29): 외곽 79.60 × 48.50, 비아 400개가 보드와 같음, 넷 75개 끊김·단락 없음, BOM 29종 49개 = 좌표 49개.
- 주문 옵션: 2층, 1.6 mm, 1 oz, 비아 0.3/(0.4/0.45), Via Covering 은 Tented. 조립은 윗면만(Economic).
- **견적(2026-12-29, 사용자가 받은 화면, 배송·세금 제외): $95.38** = 기판 19.00(기본 2.00 + ENIG 17.00) + 이코노미 조립 76.38(부품 20.94, Extended 종류 비용 37.08, 셋업 8.24, 손납땜 3.61 + 1.95, 나머지 4.56). 부품 값으로 보아 조립 2장이다.
- 비아 크기, 비아 덮기, 구멍 밀도(12만 개/m²)로 붙은 추가 비용은 없다.
- Extended 종류 비용은 SMD 12종에만 붙었다(12 × 3.09). 스루홀 3종(RJ45, CAN 단자, 확장 헤더)에는 붙지 않고 손납땜 비용만 든다. `cost.py` 의 어림은 15종으로 세어 조금 높게 나온다.
- 표면 처리는 ENIG + 초록. SoM 소켓 핀 간격이 0.4 라 HASL 보다 낫다.
