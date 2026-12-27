# 핸드오프 문서 이후 바뀐 결정

`docs/ethercat-devboard-handoff-v2.md` 는 원본 그대로 둔다. 아래 내용이 원본보다 우선한다.
`tools/easyeda/doc6.py` 가 이 파일의 핀 표도 읽어 넷리스트 대조에 쓴다.

## 2026-12-25 보드 90 × 68.58 mm, 가로 배치, 확장 헤더 2×20 [사용자 결정]

- 보드 크기 75 × 75 → 75 × 90 → **가로 90 × 세로 68.58 mm** (3543.3 × 2700 mil, 비율 1.31, 모서리 R2).
- **가로로 길게 놓는다.** 왼쪽 변 RJ45·USB-C, 오른쪽 변 CAN, 위 JTAG·EXT-R, 아래 QWIIC·EXT-L.
  핸드오프 4장(뒤쪽이 위인 세로 그림)을 반시계 방향으로 90° 돌린 것이다.
- 세로 68.58 mm 는 유지하기로 했다. 왼쪽 변에 RJ45 2개(36.2) + USB-C 2개(19.7) + M3 자리 2개(12) = 67.9 mm 가 필요해 더 줄이기 어렵다.
- 확장 헤더 몸체를 위/아래 외곽선에 맞춘다(중심 간격 63.5 mm 유지).
- 고정 구멍: **M3, 구멍 3.2 mm, 패드 5.4 mm, 중심은 양쪽 가장자리에서 3 mm** (간격 84 × 62.58 mm). 나사머리·서포트 지름 6 mm 자리를 비운다.
- 확장 헤더, JTAG, QWIIC 의 핀 이름 실크는 **바텀**, 탑에는 커넥터 이름만 둔다. 확장 헤더 이름은 MCU 핀 이름에서 P 를 뺀 것이다(PF10 → F10).
- 회로도 페이지 이름은 ETHERNET 대신 EtherCAT.
- 크리스털: X322524MOB4SI(12 pF) 대신 X322524MMB4SI(10 pF, C70583) + 12 pF×2(C1547).
- QWIIC 위쪽(CN8)은 P0 와 P1 페어 사이(가로 화면 27.2, 32.6)에 둔다. 이더넷 페어 길을 막지 않기 위해서다.
- CAN 4채널에 TVS PESD2CAN(D3~D6) 추가 [사용자 결정]. H 단자 옆 채널 사이 빈칸에 같은 모양으로 놓았고, H/L/G 실크 칸은 TVS 패드를 피해 양끝을 0.4 mm 씩 줄였다(글자 위치는 그대로).
- C5(+3V3) 와 C16(VDD_SOC) 의 자리를 맞바꿈: C16 이 C17 옆 VDD_SOC 구역에 들어가 Inner2 면이 갈라지지 않는다.
- 탑의 EXT-R 글자와 커넥터 사이를 EXT-L 과 같게(1.45 mm) 맞춤 [사용자 결정].
- PCB 는 4층(사용자 확정, 비용 우선). 규칙은 `docs/STATUS.md` 의 배선 규칙.
- 확장 헤더 2×15 → **2×20** (PZ254V-12-40P, C22465944, 재고 1,171). 중심 간격 63.5 mm 유지.
- IO 48개 → 68개. 핀 배열: 1번 5V, 2번 3V3, 3·4·39·40번 GND, 5~38번 IO 00~33.
- 남는 핀 40개 → 20개.
- 온보드와 자원이 겹치는 것: MCAN4~7(온보드 CAN), SPI7(플래시), I2C5(QWIIC), UART0(JTAG 커넥터), UART14(DBG USB). 같은 장치를 동시에 쓸 수 없다. (2026-12-25 핀 표와 대조해 MCAN4~6·I2C5·UART0·UART14 를 추가)

## 2026-12-25 확장 헤더 IO 순서를 볼 위치에 맞게 재배정 [사용자 결정: 라우팅 우선]

핸드오프 6-2, 6-3 의 EXT 번호와 위 추가분을 아래 표가 모두 대신한다. 쓰는 MCU 핀은 같고 번호(헤더 자리)만 바뀐다.

- `tools/easyeda/pcb/ratline.py assign` 으로 계산했다. 이웃 핀(PX2k, PX2k+1: UART TX/RX, I2C SDA/SCL 등)은 헤더의 같은 열에 나란히 둔다.
- 헤더 1 5V, 2 3V3, 3·4·39·40 GND 는 그대로다.

### 확장 A = EXT-L (CN10, 가로 화면 아래)

| 신호 | 핀 | 볼 | 기능 | 헤더 핀 |
|---|---|---|---|---|
| EXT_L00 | PF31 | N5 | MCAN7_TXD, PWM3_P_7, SPI7_DAT3, UART15_TXD | 5 |
| EXT_L01 | PF30 | L4 | MCAN7_RXD, PWM3_P_6, SPI7_DAT2, UART15_RXD | 6 |
| EXT_L02 | PF28 | P5 | I2C5_SDA, PWM3_P_4, SPI7_MISO, UART15_CTS | 7 |
| EXT_L03 | PF29 | M4 | I2C5_SCL, MCAN7_STBY, PWM3_P_5, SPI7_MOSI, UART15_DE, UART15_RTS | 8 |
| EXT_L04 | PF20 | N6 | SYNC1, ADC2/3_IN03, MCAN5_RXD, SPI6_SCLK | 9 |
| EXT_L05 | PF21 | L6 | LATCH0, ADC2/3_IN02, MCAN5_TXD, SPI6_CS_0 | 10 |
| EXT_L06 | PF27 | M7 | PWM3_P_3, SPI7_CS_0, UART14_CTS | 11 |
| EXT_L07 | PF26 | P6 | MCAN6_STBY, PWM3_P_2, SPI7_SCLK, UART14_DE, UART14_RTS | 12 |
| EXT_L08 | PF19 | M5 | ADC2/3_IN13, I2C6_SDA | 13 |
| EXT_L09 | PF18 | P8 | SYNC0, ADC2/3_IN11, I2C6_SCL | 14 |
| EXT_L10 | PF23 | L5 | ADC2/3_IN15, I2C7_SCL, SPI6_MOSI, UART13_TXD | 15 |
| EXT_L11 | PF22 | N8 | LATCH1, ADC2/3_IN14, I2C7_SDA, SPI6_MISO, UART13_RXD | 16 |
| EXT_L12 | PF17 | P7 | ADC2/3_IN12, MCAN4_RXD, UART12_RXD | 17 |
| EXT_L13 | PF16 | N7 | ADC2/3_IN08, MCAN4_TXD, UART12_TXD | 18 |
| EXT_L14 | PF04 | M8 | ADC0/1_IN03, MCAN1_RXD, SEI0_CK, SPI5_SCLK | 19 |
| EXT_L15 | PF05 | L8 | ADC0/1_IN02, MCAN1_TXD, SPI5_CS_0 | 20 |
| EXT_L16 | PF15 | P9 | ADC0/1_IN07, MCAN3_TXD, SEI3_TX, UART11_TXD | 21 |
| EXT_L17 | PF14 | N9 | ADC0/1_IN06, MCAN3_RXD, SEI3_RX, UART11_RXD | 22 |
| EXT_L18 | PF10 | P10 | ADC0/1_IN01, SPI4_SCLK | 23 |
| EXT_L19 | PF11 | L9 | ADC0/1_IN00, SEI2_CK, SPI4_CS_0 | 24 |
| EXT_L20 | PF03 | M9 | ADC0/1_IN13, I2C2_SDA, SEI1_CK | 25 |
| EXT_L21 | PF02 | P11 | ADC0/1_IN11, I2C2_SCL | 26 |
| EXT_L22 | PF00 | N10 | ADC0/1_IN08, MCAN0_TXD, SEI1_TX, UART8_TXD | 27 |
| EXT_L23 | PF01 | L10 | ADC0/1_IN12, MCAN0_RXD, SEI1_RX, UART8_RXD | 28 |
| EXT_L24 | PF09 | M10 | ADC0/1_IN09, I2C0_SDA, MCAN2_RXD, SEI2_RX, UART10_RXD | 29 |
| EXT_L25 | PF08 | L11 | ADC0/1_IN10, I2C0_SCL, MCAN2_TXD, SEI2_TX, UART10_TXD | 30 |
| EXT_L26 | PF12 | N11 | ADC0/1_IN05, I2C1_SDA, SEI3_CK, SPI4_MISO | 31 |
| EXT_L27 | PF13 | N12 | ADC0/1_IN04, I2C1_SCL, SPI4_MOSI | 32 |
| EXT_L28 | PF06 | P12 | ADC0/1_IN14, I2C3_SDA, SEI0_RX, SPI5_MISO, UART9_RXD | 33 |
| EXT_L29 | PF07 | M11 | ADC0/1_IN15, I2C3_SCL, SEI0_TX, SPI5_MOSI, UART9_TXD | 34 |
| EXT_L30 | PE05 | P13 | DAO_LN, MCAN1_TXD, PWM0_P_5, QEI0_Z, SEI0_DE, SPI1_CS_0, UART1_DE, UART1_RTS | 35 |
| EXT_L31 | PE04 | N13 | DAO_RN, MCAN1_RXD, PWM0_P_4, QEI0_H0, RDC1_PWM_P, SEI0_CK, SPI1_SCLK, UART1_CTS | 36 |
| EXT_L32 | PF25 | L7 | I2C4_SDA, MCAN6_RXD, PWM3_P_1, SPI7_CS_1, UART14_RXD | 37 |
| EXT_L33 | PE03 | N14 | I2C2_SDA, MCAN1_STBY, PWM0_P_3, QEI0_F, RDC1_PWM_N, SEI1_CK, SPI0_CS_3, UART0_CTS | 38 |

### 확장 B = EXT-R (CN11, 가로 화면 위)

| 신호 | 핀 | 볼 | 기능 | 헤더 핀 |
|---|---|---|---|---|
| EXT_R00 | PB00 | E1 | MCAN0_TXD, PWM0_P_0, SEI1_TX, UART8_TXD | 5 |
| EXT_R01 | PB01 | E2 | MCAN0_RXD, PWM0_P_1, SEI1_RX, UART8_RXD | 6 |
| EXT_R02 | PB02 | D1 | I2C2_SCL, MCAN0_STBY, PWM0_P_2, QEI0_H1, SEI1_DE, UART8_DE, UART8_RTS | 7 |
| EXT_R03 | PB03 | D2 | I2C2_SDA, MCAN1_STBY, PWM0_P_3, QEI0_F, SEI1_CK, SPI4_CS_3, UART8_CTS | 8 |
| EXT_R04 | PB04 | C1 | MCAN1_RXD, PWM0_P_4, QEI0_H0, SEI0_CK, SPI5_SCLK, UART9_CTS | 9 |
| EXT_R05 | PB05 | C2 | MCAN1_TXD, PWM0_P_5, QEI0_Z, SEI0_DE, SPI5_CS_0, UART9_DE, UART9_RTS | 10 |
| EXT_R06 | PB09 | D4 | I2C0_SDA, MCAN2_RXD, PWM1_P_1, SEI2_RX, SPI4_CS_1, UART10_RXD | 11 |
| EXT_R07 | PB08 | D3 | I2C0_SCL, MCAN2_TXD, PWM1_P_0, SEI2_TX, SPI4_CS_2, UART10_TXD | 12 |
| EXT_R08 | PB07 | E4 | I2C3_SCL, PWM0_P_7, QEI0_A, SEI0_TX, SPI5_MOSI, UART9_TXD | 13 |
| EXT_R09 | PB06 | E3 | I2C3_SDA, PWM0_P_6, QEI0_B, SEI0_RX, SPI5_MISO, UART9_RXD | 14 |
| EXT_R10 | PC01 | A6 | MCAN0_RXD, UART0_RXD | 15 |
| EXT_R11 | PC00 | B5 | MCAN0_TXD, UART0_TXD | 16 |
| EXT_R12 | PC11 | C6 | SPI1_CS_0 | 17 |
| EXT_R13 | PC10 | D5 | SPI1_SCLK | 18 |
| EXT_R14 | PC03 | A7 | I2C2_SDA | 19 |
| EXT_R15 | PC02 | B6 | I2C2_SCL | 20 |
| EXT_R16 | PC13 | C7 | I2C1_SCL, SPI1_MOSI | 21 |
| EXT_R17 | PC12 | D6 | I2C1_SDA, SEI2_CK, SPI1_MISO | 22 |
| EXT_R18 | PC05 | A8 | MCAN1_TXD, SPI0_CS_0 | 23 |
| EXT_R19 | PC04 | B7 | MCAN1_RXD, SEI0_CK, SPI0_SCLK | 24 |
| EXT_R20 | PC08 | B9 | I2C0_SCL, MCAN2_TXD, UART2_TXD | 25 |
| EXT_R21 | PC09 | C5 | I2C0_SDA, MCAN2_RXD, UART2_RXD | 26 |
| EXT_R22 | PC07 | A9 | I2C3_SCL, SEI0_TX, SPI0_MOSI, UART1_TXD | 27 |
| EXT_R23 | PC06 | B8 | I2C3_SDA, SEI0_RX, SPI0_MISO, UART1_RXD | 28 |
| EXT_R24 | PC15 | C8 | MCAN3_TXD, SEI2_TX, UART3_TXD | 29 |
| EXT_R25 | PC14 | D7 | MCAN3_RXD, SEI2_RX, UART3_RXD | 30 |
| EXT_R26 | PC19 | B10 | I2C6_SDA | 31 |
| EXT_R27 | PC18 | A10 | I2C6_SCL | 32 |
| EXT_R28 | PC17 | C9 | MCAN4_RXD, UART4_RXD | 33 |
| EXT_R29 | PC16 | D8 | MCAN4_TXD, UART4_TXD | 34 |
| EXT_R30 | PC21 | B11 | MCAN5_TXD, SPI3_CS_0 | 35 |
| EXT_R31 | PC20 | A11 | MCAN5_RXD, SEI1_CK, SPI3_SCLK | 36 |
| EXT_R32 | PC23 | A13 | I2C7_SCL, SEI1_TX, SPI3_MOSI, UART5_TXD | 37 |
| EXT_R33 | PC22 | A12 | I2C7_SDA, SEI1_RX, SPI3_MISO, UART5_RXD | 38 |

## 2026-12-25 RJ45 간격 [배치 중 발견]

- 핸드오프의 RJ45 중심 ±8.3 mm 는 HR911105A 실드 핀 구멍(1.8 mm)이 가운데에서 겹친다(간격 1.1 mm). **±9.1 mm** 로 벌렸다.

## 2026-12-25 부품 위치 (핸드오프 4장과 다른 것) [사용자 의견 반영]

핸드오프 좌표계(mm, 뒤쪽 RJ45 변 y 39, 앞쪽 CAN 변 y -51) 기준. 실제 값은 `tools/easyeda/pcb/place.py` 가 원본이다.

- MCU y -3 → **-8** (RJ45 쪽에 치우치지 않게 보드 중심 쪽으로). 
- 배선이 덜 꼬이도록 볼 위치에 맞춰 옮겼다 (가로 화면 기준): 플래시·EEPROM 과 CFG·ID 스위치는 MCU 위쪽 두 열, LED 5개(PWR U0 U1 ERR RUN)는 MCU 아래 한 줄, 버튼은 뒤에 가장자리로 옮겼다(아래 항목).
- USB-C x **±23.2** (M3 서포트와 간격 확보).
- 부품 사이는 최소 0.15 mm 를 띄우고, 0402 는 약 1.6 mm 간격으로 놓는다.

## 2026-12-25 CAN 단자를 고정형 나사 단자로 [사용자 제안]

- KF2EDGR-3.5-3P(착탈식 소켓, C441172) → **KF350-3.5-3P** (고정형 나사 단자, C474893, 재고 10,306).
- 이유: 착탈식은 전선을 물리는 플러그를 따로 사야 한다. 고정형은 단자 하나로 끝난다.
- 핀 순서는 그대로 1 CANH, 2 CANL, 3 GND.

## 2026-12-25 버튼을 가장자리로, QWIIC 은 수직형으로, 유저 버튼 추가 [사용자 제안]

- 버튼: TS-1187A(5.1 mm, C318884) → **SKRPACE010** (4.2 × 3.2 mm, C139797, 재고 85,118). 사용자의 BARAM-FTDI-JTAG 보드와 같은 부품.
  자리는 QWIIC 이 있던 아래쪽(EXT-L 쪽) 가장자리, 왼쪽부터 RESET, BOOT, USER. 확장보드를 꽂은 상태에서도 누를 수 있다.
- QWIIC: 측면형 SM04B → **수직형 BM04B-SRSS-TB** (C160390, 재고 3,494). RJ45 와 확장 헤더 사이(가로 x 27.2 mm)에 2개.
  1번 핀 위치는 KiCad 표준 풋프린트와 비교해 같은 것을 확인했다. 핀 순서는 그대로 1 GND, 2 3V3, 3 SDA, 4 SCL.
- CAN 단자 실크: 안쪽에 H|L|G 칸, 가장자리 쪽에 전선이 들어가는 방향 화살표.
- 유저 버튼 SW9: 10k 풀업(R46), 누르면 LOW. 남는 핀 20개 → 19개.

| 구분 | 신호 | 핀 | 볼 |
|---|---|---|---|
| 추가 신호 | BTN_USER | PA09 | F1 |

## 2026-12-25 UART 분리 [사용자 결정]

- 핸드오프는 DEBUG USB-C(CH343P)를 UART0 에 두었지만, **CH343P 를 UART14 로 옮기고 UART0(PA00/PA01, DBG_TX/DBG_RX)은 JTAG 커넥터 7·8번 전용**으로 쓴다. 두 커넥터를 동시에 꽂아도 서로 막지 않는다.
- CH343P TXD 의 직렬 저항 R32(1k)는 뺐다. 번호 R32 는 비워 둔다.
- DEBUG USB 로는 UART ISP 를 할 수 없다(부트롬은 UART0). ISP 는 USB0 커넥터나 JTAG 쪽 UART0 으로 한다.
- UART14 는 확장 헤더에 RX(PF25)만 나와 있어 헤더에서 잃는 UART 는 없다. 남는 핀 19개 → 17개.

| 구분 | 신호 | 핀 | 볼 |
|---|---|---|---|
| 추가 신호 | UART14_TX | PB24 | A2 |
| 추가 신호 | UART14_RX | PB25 | B1 |

## 2026-12-25 2.54 mm 만능기판 결합 [사용자 요청, 확인만]

- 확장 헤더 80핀은 모두 하나의 2.54 mm 격자에 있다(어긋남 0). 두 헤더는 25칸(63.5 mm) 떨어져 있어 세로 27칸 이상인 만능기판을 양쪽에 바로 꽂을 수 있다.
  헤더 간격 63.5 mm 와 열 위치를 바꾸면 깨지므로 두 헤더는 함께 움직여야 한다.
- RJ45(높이 13.5 mm)와 CAN 단자(8.8 mm) 위는 덮지 못하므로 기판은 가로 x 30–82 mm 안쪽에 둔다.

## 2026-12-27 전원 경로 보강 [사용자 승인]

- +3V3: L3 출력 쪽에 비아 3개를 더했다(탑 → Inner2 전원면).
- USB 5 V 입력: U2.1·U3.1(LM66100) 앞 선 폭을 0.254 → 0.5 mm 로 넓혔다.
- VDD_SOC: Inner2 구역을 F6 볼 비아 자리만 0.3 mm 넓혔다.
- EasyEDA 물리 적층을 2층 값에서 JLC04161H-7628(4층)로 바꿨다. 주문 옵션과 같다.
- 회로와 부품, 핀 배정은 그대로다(BOM·CPL 변화 없음).
