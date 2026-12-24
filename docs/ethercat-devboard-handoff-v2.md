# HPM6E8Y EtherCAT 소형 개발보드: 세션 전달 문서 v2

작성: 2026-12-25. v1(2026-12-24)을 대신한다. 배치와 핀 배정까지 정했고, 회로도와 저장소는 아직 없다.

표시:
- **[결정]** 사용자가 정한 것
- **[제안]** Claude가 정해 넣었고 사용자가 따로 확정하지 않은 것
- **[확인]** 제조사 문서, hpm_sdk, SOES 소스, JLCPCB 페이지에서 확인한 것
- **[미확인]** 설계나 구현에 쓰기 전에 확인할 것

---

## 1. 목표와 다음 작업

- **[결정]** HPM6E8YIGN1으로 일반 용도의 EtherCAT 개발보드를 만든다. 모터 전용 핀은 없다.
- **[결정]** Claude Code를 EasyEDA에 연결해 AI로 회로도와 아트웍을 해보는 것이 큰 목적이다.
- **[결정]** EtherCAT 슬레이브 스택은 **SOES 포팅을 기본**으로 한다. Beckhoff SSC는 쓰지 않는다.
- **[결정]** 부품은 JLCPCB 재고품. 개발 환경은 mac.
- **[결정]** 케이스와 LCD는 보류. LCD 커넥터는 넣지 않는다.

**다음 순서**
1. mac에서 EasyEDA 연결을 LED와 저항 정도의 작은 회로로 시험한다 (8장). 안 되면 방법을 다시 정한다.
2. 데이터시트 PDF 원문으로 6장의 볼 번호를 대조한다.
3. 회로도를 전원, MCU, PHY/RJ45, USB, CAN, 나머지 순으로 그린다. 블록마다 넷리스트를 다시 읽어 6장과 비교한다.
4. 배치는 4장의 좌표를 따르고, 배선은 이더넷과 USB 차동쌍, DCDC, BGA 팬아웃을 사용자가 직접 검토한다.

SOES 준비(7장)는 하드웨어와 별개로 먼저 시작할 수 있다.

**참고 화면** (사용자 계정에서만 열린다)
- 3D 배치: https://claude.ai/artifact/9Q9mGRPdbtsq3efsTM3tXS
- 핀 배정표: https://claude.ai/artifact/XQ4h7bE3YEXBvUFNXopUEA

---

## 2. 확정된 구성 [결정]

| 위치 | 내용 |
|---|---|
| 뒤 | USB-C(USB), RJ45 P1 OUT, RJ45 P0 IN, USB-C(DEBUG) |
| 왼쪽 옆면 | Qwiic 앵글 2개, 확장 A 2×15 |
| 오른쪽 옆면 | JTAG 앵글 10핀, 확장 B 2×15 |
| 앞 | CAN-FD 4채널, 나사식 착탈 단자 (CANH, CANL, GND) |
| 안쪽 | MCU, 저장용 플래시, ESC EEPROM, ID/CFG 스위치, BOOT/RESET, LED |

- 75 × 75 mm, 1.6 mm. 부품은 윗면에만 둔다.
- 좌우 대칭과 정렬이 중요하다. 짝이 없는 것은 JTAG 1개와 Qwiic 2개, 3.3 V 전원부(왼쪽)와 USB-UART(오른쪽), EEPROM과 플래시의 크기, EEPROM 풀업, ERR LED 색이다.
- 전원은 USB-C만 쓴다. 12~24 V 입력은 뺐다.
- SD 카드는 넣지 않는다. 이 MCU에는 SD 전용 컨트롤러가 없고 SPI 방식만 된다 [확인].
- 엔코더 포트와 RS-485는 뺐다. 신호는 확장 헤더로 나온다 [제안].

---

## 3. 회로 메모

**전원 [제안]**
- USB-C 2개 → 포트마다 PTC → LM66100 → 보드 5 V → TLV62569 → 3.3 V
- 확장 헤더의 5 V는 출력이자 입력이다. 헤더 쪽에는 보호 회로가 없다.
- USB-C는 각각 CC1, CC2에 5.1 kΩ 풀다운. ESD 소자는 포트마다 하나.
- MCU는 600 MHz, 두 코어, 주변장치를 모두 켰을 때 3.3 V에서 약 362 mA (25 ℃) [확인, 데이터시트]
- VDD_SOC는 내부 DCDC로 만든다. 인덕터와 콘덴서 값은 데이터시트를 따른다.

**이더넷 [확인]**
- PHY마다 RBIAS 2.49 kΩ, LDO 디커플링 10 µF + 0.1 µF. PHY 핀은 트랜스포머에 직접 연결한다.
- 전원 인가 후 MDIO 접근까지 5 ms 이상, PHY RSTn Low 200 ns 이상
- 같은 RJ45로 일반 이더넷(100M)도 가능하다. PHY0(PV 핀)은 ESC 포트 0과 TSW 포트 1, PHY1(PW 핀)은 ESC 포트 1, TSW 포트 2, ENET에 연결된다. 내장 PHY로 일반 이더넷을 쓰는 공식 예제는 찾지 못했다 [미확인].
- TSW 포트 1의 관리 핀은 PA30이 MDC, PA31이 MDIO로 ESC, ENET과 반대다.

**CAN**
- TCAN1044V의 VIO는 3.3 V, VCC는 5 V. 채널마다 120 Ω 종단을 스위치로 끊는다. 비절연 [제안].

**부팅**
- BOOT_MODE[1:0] = PA03, PA02. `00` 플래시, `01`과 `10` UART0/USB0 ISP, `11` 금지 [확인]
- BOOT 버튼은 PA02를 High로 올린다. PA03은 Low 고정.
- DEBUG USB-C(CH343P)는 UART0에 연결해 로그와 UART ISP에 함께 쓴다.

**플래시와 EEPROM**
- 내장 4 MB는 프로그램용. 외부 W25Q128(16 MB)은 SPI7 4선 방식의 저장 전용이며 여기서 프로그램을 실행하지 않는다. FatFs나 littlefs를 올린다.
- XPI0 CB 핀은 확장 B에 배정돼 있다.
- ESC EEPROM은 실제로 실장한다. SDA, SCL 풀업이 필요하다.

**JTAG**
- 10핀 순서는 사용자의 BARAM-JTAG 회로도에서 가져온다. 추측하지 말 것.

---

## 4. 배치 좌표

원점은 좌우 중심이고, 보드는 x -37.5~37.5, y -36~39이다. y가 큰 쪽이 뒤(RJ45)다. 부품 중심 기준이며 몸체 간섭만 확인했다.

| 부품 | x, y (mm) | 메모 |
|---|---|---|
| MCU | 0, -3 | 1번 볼(A1)이 오른쪽 뒤. PHY 볼이 RJ45를 향함 |
| RJ45 P0 IN / P1 OUT | ±8.3, 뒤 가장자리 | P0이 오른쪽 |
| USB-C USB / DEBUG | ±24.4, 뒤 가장자리 | USB가 왼쪽 |
| 확장 A / B | ∓31.75, 가운데 -10.16 | y -27.94~7.62에 핀 15줄, 중심 간격 63.5 mm |
| Qwiic 2개 | 왼쪽 옆면, y 24.6 / 13.0 |  |
| JTAG | 오른쪽 옆면, y 18.8 |  |
| BOOT / RESET | ∓5.08, 8.6 |  |
| EEPROM / FLASH | ∓12.3, -3 |  |
| ID / CFG 스위치 | ∓20.96, -3 |  |
| 크리스털 | 0, -13.6 |  |
| CAN1~4 단자 | -20.955, -6.985, 6.985, 20.955, 앞 가장자리 | 트랜시버 y -20.2 |
| 고정 구멍 M2.5 4개 | ±34, 35.5 / ±34, -32.5 | 간격 68 × 68 mm, 가장자리에서 3.5 mm |

**적층 조건**
- 8.5 mm 소켓이면 보드 사이가 11 mm이다. RJ45는 13.5 mm라 적층 보드가 덮을 수 없다.
- BOOT/RESET을 누르려면 적층 보드의 뒤쪽 가운데를 y 5.5 근처까지 파야 한다.
- 적층 보드와 함께 쓰기 쉬운 고정 구멍은 앞쪽 2개다.

---

## 5. 부품

재고는 2026-12-24 저녁~25일 새벽의 JLCPCB 값이다. 주문 전에 다시 볼 것.

| 용도 | 수량 | 품번 | JLCPCB | 재고 |
|---|---|---|---|---|
| MCU | 1 | HPM6E8YIGN1 | C49451876 | 83 (주문 가능 70) |
| RJ45 (트랜스포머 내장) | 2 | HR911105A | C12074 | 59,470 |
| CAN-FD 트랜시버 | 4 | TCAN1044VDRQ1 | C1852061 | 20,224 |
| CAN 단자 3핀 3.5 mm | 4 | KF2EDGR-3.5-3P | C441172 | 11,955 |
| CAN 플러그 (따로 구매) | 4 | KF2EDGK-3.5-3P | C440848 | 8,322 |
| CAN 종단 스위치 | 4 | DSHP01TSGER | C3293141 | 28,574 |
| USB-C | 2 | TYPE-C-31-M-12 | C165948 | 184,458 |
| USB-UART | 1 | CH343P | C2846043 | 27,146 |
| 5 V 역류 방지 | 2 | LM66100DCKR | C2869734 | 19,143 |
| 5 V → 3.3 V | 1 | TLV62569DBVR | C141836 | 518,528 |
| 저장용 플래시 16 MB | 1 | W25Q128JVSIQ | C97521 | 73,478 |
| ESC EEPROM 32 Kbit | 1 | AT24C32M/TR | C2688466 | 12,352 |
| 크리스털 24 MHz, 12 pF | 1 | X322524MOB4SI | C70590 | 195,854 |
| 확장 헤더 2×15 | 2 | PZ254V-12-30P | C22465939 | 986 |
| JTAG 10핀 앵글 | 1 | Molex 53261-1071 | C564042 | 11,550 |
| Qwiic 앵글 | 2 | SM04B-SRSS-TB | C160404 | 54,933 |
| ID/CFG 스위치 4비트 | 2 | DSHP04TSGER | C3293144 | 49,773 |
| BOOT/RESET 버튼 | 2 | TS-1187A-B-A-B | C318884 | 603,449 |

- MCU는 재고가 적다. 확정되면 JLCPCB 부품 보관함에 먼저 확보하는 것을 권한다. 구매는 사용자가 결정한다.
- 플러그는 조립에 들어가지 않으므로 LCSC 등에서 따로 산다.
- 같은 Molex 커넥터의 다른 번호 C17429189는 재고가 0이었다.
- **품번 미정:** 3.3 V용 인덕터, PTC, USB ESD, LED, 종단 저항, 콘덴서, 풀업
- HR911105A는 0~70 ℃ 등급이다.

---

## 6. 핀 배정

핀 기능 이름은 hpm_sdk `hpm_iomux.h`(커밋 ccc5ec4)와 스크립트로 대조했다. 볼 번호는 데이터시트 Rev0.10에서 자동 추출했고 196개에 중복과 누락이 없다. **회로에 넣기 전에 PDF 원문과 대조할 것.**

### 6-1. 보드 신호

| 기능 | 신호 | 핀 | 볼 | 핀 기능 (SDK 이름) |
|---|---|---|---|---|
| EtherCAT PHY | PHY1_RD_N | PA16 | L1 | 아날로그 (PHY 전용) |
| EtherCAT PHY | PHY1_RD_P | PA17 | L2 | 아날로그 (PHY 전용) |
| EtherCAT PHY | PHY1_TD_N | PA18 | K1 | 아날로그 (PHY 전용) |
| EtherCAT PHY | PHY1_TD_P | PA19 | K2 | 아날로그 (PHY 전용) |
| EtherCAT PHY | PHY0_RD_N | PA20 | J1 | 아날로그 (PHY 전용) |
| EtherCAT PHY | PHY0_RD_P | PA21 | J2 | 아날로그 (PHY 전용) |
| EtherCAT PHY | PHY0_TD_N | PA22 | H1 | 아날로그 (PHY 전용) |
| EtherCAT PHY | PHY0_TD_P | PA23 | H2 | 아날로그 (PHY 전용) |
| EtherCAT PHY | PHY1_RBIAS | PA24 | K3 | 아날로그 (PHY 전용) |
| EtherCAT PHY | PHY1_LED1 | PA25 | K4 | ESC0_CTR_0 |
| EtherCAT PHY | PHY1_LED0 | PA26 | J3 | 아날로그 (PHY 전용) |
| EtherCAT PHY | PHY0_RBIAS | PA27 | J4 | 아날로그 (PHY 전용) |
| EtherCAT PHY | PHY0_LED1 | PA28 | J5 | ESC0_CTR_1 |
| EtherCAT PHY | PHY0_LED0 | PA29 | H3 | 아날로그 (PHY 전용) |
| EtherCAT PHY | MDIO | PA30 | H4 | ESC0_MDIO |
| EtherCAT PHY | MDC | PA31 | H5 | ESC0_MDC |
| CAN-FD | CAN4_TX | PC24 | B14 | MCAN6_TXD |
| CAN-FD | CAN4_RX | PC25 | C14 | MCAN6_RXD |
| CAN-FD | CAN4_STB | PC26 | D14 | MCAN6_STBY |
| CAN-FD | CAN3_STB | PC29 | E13 | MCAN7_STBY |
| CAN-FD | CAN3_RX | PC30 | F14 | MCAN7_RXD |
| CAN-FD | CAN3_TX | PC31 | F13 | MCAN7_TXD |
| CAN-FD | CAN2_TX | PD16 | G12 | MCAN4_TXD |
| CAN-FD | CAN2_RX | PD17 | H14 | MCAN4_RXD |
| CAN-FD | CAN2_STB | PD18 | H13 | MCAN4_STBY |
| CAN-FD | CAN1_STB | PD19 | H12 | MCAN5_STBY |
| CAN-FD | CAN1_RX | PD20 | J14 | MCAN5_RXD |
| CAN-FD | CAN1_TX | PD21 | J13 | MCAN5_TXD |
| JTAG | JTAG_TDO | PA04 | F2 | JTAG_TDO |
| JTAG | JTAG_TDI | PA05 | F3 | JTAG_TDI |
| JTAG | JTAG_TCK | PA06 | F4 | JTAG_TCK |
| JTAG | JTAG_TMS | PA07 | F5 | JTAG_TMS |
| JTAG | JTAG_TRST | PA08 | G1 | JTAG_TRST |
| 디버그 UART | DBG_TX | PA00 | G2 | UART0_TXD |
| 디버그 UART | DBG_RX | PA01 | G3 | UART0_RXD |
| 부팅 | BOOT_MODE0 | PA02 | G4 | GPIO_A_02 |
| 부팅 | BOOT_MODE1 | PA03 | G5 | GPIO_A_03 |
| EtherCAT LED | LED_RUN | PE01 | M13 | ESC0_CTR_5 |
| EtherCAT LED | LED_ERR | PE02 | M12 | ESC0_CTR_6 |
| ESC EEPROM | EE_SCL | PD02 | D10 | ESC0_SCL |
| ESC EEPROM | EE_SDA | PD03 | C11 | ESC0_SDA |
| Qwiic | QWIIC_SDA | PD28 | J11 | I2C5_SDA |
| Qwiic | QWIIC_SCL | PD29 | J10 | I2C5_SCL |
| ID 스위치 | ID0 | PD04 | D11 | GPIO_D_04 |
| ID 스위치 | ID1 | PD05 | B12 | GPIO_D_05 |
| ID 스위치 | ID2 | PD06 | C12 | GPIO_D_06 |
| ID 스위치 | ID3 | PD07 | B13 | GPIO_D_07 |
| 사용자 LED | LED_USER0 | PD30 | K12 | GPIO_D_30 |
| 사용자 LED | LED_USER1 | PD31 | K11 | GPIO_D_31 |
| 전원 감시 | V5_SENSE (ADC2/3_IN10) | PF24 | M6 | GPIO_F_24 |
| CFG 스위치 | CFG0 | PD08 | C13 | GPIO_D_08 |
| CFG 스위치 | CFG1 | PD09 | D12 | GPIO_D_09 |
| CFG 스위치 | CFG2 | PD10 | E12 | GPIO_D_10 |
| CFG 스위치 | CFG3 | PD11 | E11 | GPIO_D_11 |
| 저장용 플래시 | FLASH_CLK | PB26 | A3 | SPI7_SCLK |
| 저장용 플래시 | FLASH_CS | PB27 | B2 | SPI7_CS_0 |
| 저장용 플래시 | FLASH_IO1 | PB28 | A4 | SPI7_MISO |
| 저장용 플래시 | FLASH_IO0 | PB29 | B3 | SPI7_MOSI |
| 저장용 플래시 | FLASH_IO2 | PB30 | A5 | SPI7_DAT2 |
| 저장용 플래시 | FLASH_IO3 | PB31 | B4 | SPI7_DAT3 |
| USB | USB0_DP | 전용 | L14 |  |
| USB | USB0_DN | 전용 | L13 |  |
| USB | USB0_VBUS | 전용 | L12 |  |
| 클럭 | XTALI / XTALO | 전용 | K14 / K13 | 24 MHz |

- PHY 리셋은 내부 GPIO PV12(PHY0), PW12(PHY1). 기준 클럭은 PW20, PW21의 ESC0_REFCK.
- 링크 입력은 CTR 1(포트 0), CTR 0(포트 1). RUN LED의 SDK 기본값 CTR 1은 링크 입력과 겹쳐 CTR 5로 옮겼다.
- CAN1~4의 컨트롤러는 차례로 MCAN5, MCAN4, MCAN7, MCAN6이다. 배선이 교차하지 않게 고른 순서다.

### 6-2. 확장 A (왼쪽, 2×15)

| 신호 | 핀 | 볼 | 주요 기능 |
|---|---|---|---|
| EXT_L00 | PF00 | N10 | ADC0/1_IN08, MCAN0_TXD, SEI1_TX, UART8_TXD |
| EXT_L01 | PF01 | L10 | ADC0/1_IN12, MCAN0_RXD, SEI1_RX, UART8_RXD |
| EXT_L02 | PF02 | P11 | ADC0/1_IN11, I2C2_SCL |
| EXT_L03 | PF03 | M9 | ADC0/1_IN13, I2C2_SDA, SEI1_CK |
| EXT_L04 | PF04 | M8 | ADC0/1_IN03, MCAN1_RXD, SEI0_CK, SPI5_SCLK |
| EXT_L05 | PF05 | L8 | ADC0/1_IN02, MCAN1_TXD, SPI5_CS_0 |
| EXT_L06 | PF06 | P12 | ADC0/1_IN14, I2C3_SDA, SEI0_RX, SPI5_MISO, UART9_RXD |
| EXT_L07 | PF07 | M11 | ADC0/1_IN15, I2C3_SCL, SEI0_TX, SPI5_MOSI, UART9_TXD |
| EXT_L08 | PF08 | L11 | ADC0/1_IN10, I2C0_SCL, MCAN2_TXD, SEI2_TX, UART10_TXD |
| EXT_L09 | PF09 | M10 | ADC0/1_IN09, I2C0_SDA, MCAN2_RXD, SEI2_RX, UART10_RXD |
| EXT_L10 | PF10 | P10 | ADC0/1_IN01, SPI4_SCLK |
| EXT_L11 | PF11 | L9 | ADC0/1_IN00, SEI2_CK, SPI4_CS_0 |
| EXT_L12 | PF12 | N11 | ADC0/1_IN05, I2C1_SDA, SEI3_CK, SPI4_MISO |
| EXT_L13 | PF13 | N12 | ADC0/1_IN04, I2C1_SCL, SPI4_MOSI |
| EXT_L14 | PF14 | N9 | ADC0/1_IN06, MCAN3_RXD, SEI3_RX, UART11_RXD |
| EXT_L15 | PF15 | P9 | ADC0/1_IN07, MCAN3_TXD, SEI3_TX, UART11_TXD |
| EXT_L16 | PF16 | N7 | ADC2/3_IN08, MCAN4_TXD, UART12_TXD |
| EXT_L17 | PF17 | P7 | ADC2/3_IN12, MCAN4_RXD, UART12_RXD |
| EXT_L18 | PF18 | P8 | SYNC0, ADC2/3_IN11, I2C6_SCL |
| EXT_L19 | PF19 | M5 | ADC2/3_IN13, I2C6_SDA |
| EXT_L20 | PF20 | N6 | SYNC1, ADC2/3_IN03, MCAN5_RXD, SPI6_SCLK |
| EXT_L21 | PF21 | L6 | LATCH0, ADC2/3_IN02, MCAN5_TXD, SPI6_CS_0 |
| EXT_L22 | PF22 | N8 | LATCH1, ADC2/3_IN14, I2C7_SDA, SPI6_MISO, UART13_RXD |
| EXT_L23 | PF23 | L5 | ADC2/3_IN15, I2C7_SCL, SPI6_MOSI, UART13_TXD |

### 6-3. 확장 B (오른쪽, 2×15)

| 신호 | 핀 | 볼 | 주요 기능 |
|---|---|---|---|
| EXT_R00 | PC00 | B5 | MCAN0_TXD, UART0_TXD |
| EXT_R01 | PC01 | A6 | MCAN0_RXD, UART0_RXD |
| EXT_R02 | PC02 | B6 | I2C2_SCL |
| EXT_R03 | PC03 | A7 | I2C2_SDA |
| EXT_R04 | PC04 | B7 | MCAN1_RXD, SEI0_CK, SPI0_SCLK |
| EXT_R05 | PC05 | A8 | MCAN1_TXD, SPI0_CS_0 |
| EXT_R06 | PC06 | B8 | I2C3_SDA, SEI0_RX, SPI0_MISO, UART1_RXD |
| EXT_R07 | PC07 | A9 | I2C3_SCL, SEI0_TX, SPI0_MOSI, UART1_TXD |
| EXT_R08 | PC08 | B9 | I2C0_SCL, MCAN2_TXD, UART2_TXD |
| EXT_R09 | PC09 | C5 | I2C0_SDA, MCAN2_RXD, UART2_RXD |
| EXT_R10 | PC10 | D5 | SPI1_SCLK |
| EXT_R11 | PC11 | C6 | SPI1_CS_0 |
| EXT_R12 | PC12 | D6 | I2C1_SDA, SEI2_CK, SPI1_MISO |
| EXT_R13 | PC13 | C7 | I2C1_SCL, SPI1_MOSI |
| EXT_R14 | PC14 | D7 | MCAN3_RXD, SEI2_RX, UART3_RXD |
| EXT_R15 | PC15 | C8 | MCAN3_TXD, SEI2_TX, UART3_TXD |
| EXT_R16 | PC16 | D8 | MCAN4_TXD, UART4_TXD |
| EXT_R17 | PC17 | C9 | MCAN4_RXD, UART4_RXD |
| EXT_R18 | PC18 | A10 | I2C6_SCL |
| EXT_R19 | PC19 | B10 | I2C6_SDA |
| EXT_R20 | PC20 | A11 | MCAN5_RXD, SEI1_CK, SPI3_SCLK |
| EXT_R21 | PC21 | B11 | MCAN5_TXD, SPI3_CS_0 |
| EXT_R22 | PC22 | A12 | I2C7_SDA, SEI1_RX, SPI3_MISO, UART5_RXD |
| EXT_R23 | PC23 | A13 | I2C7_SCL, SEI1_TX, SPI3_MOSI, UART5_TXD |

- 양쪽 30핀 중 24핀이 IO, 6핀이 전원이다. 초안은 1번 5 V, 2번 3.3 V, 3, 4, 29, 30번 GND, 5~28번이 IO 00~23 [제안].
- 두 표에는 PWM, QEI, SDM 기능을 적지 않았다. 핀 배정표 시트에 있다.

### 6-4. 남는 핀 40개

PA09(F1), PB00(E1), PB01(E2), PB02(D1), PB03(D2), PB04(C1), PB05(C2), PB06(E3), PB07(E4), PB08(D3), PB09(D4), PB10(C3), PB11(C4), PB24(A2), PB25(B1), PC27(D13), PC28(E14), PD00(D9), PD01(C10), PD12(F12), PD13(F11), PD14(G14), PD15(G13), PD22(J12), PD23(F10), PD24(G11), PD25(G10), PD26(H11), PD27(H10), PE00(M14), PE03(N14), PE04(N13), PE05(P13), PF25(L7), PF26(P6), PF27(M7), PF28(P5), PF29(M4), PF30(L4), PF31(N5)

### 6-5. 전원과 전용 볼

| 이름 | 볼 |
|---|---|
| VSS | A1, P1, N3, E5, K5, F7, G7, H7, J7, F8, G8, E10, K10, A14, P14 |
| VSSA | H8 |
| DCDC_IN | M1, M2 |
| DCDC_GND | N1, P2 |
| DCDC_LP | N2, P3 |
| VDD_SOC | F6, G6, F9, G9, H9 |
| VIO_B01 | E6, K6, E7, E8 |
| VPMC | P4 |
| VBAT | N4 |
| VANA | J9 |
| VPLL/VUSB | E9 |
| VREFH | K9 |
| VREFL | J8 |
| VDD_PHY0CAP | J6 |
| VDD_PHY1CAP | H6 |
| VDD_OTPCAP | K7 |
| VDD_PMCCAP | K8 |
| RSTN | M3 |
| WKUP | L3 |

BGA196의 I/O는 3.3 V 전용이다 [확인].

---

## 7. 펌웨어: SOES 포팅

사용자는 AM263P에 SOES를 포팅한 경험이 있다. 응용 계층과 오브젝트 딕셔너리는 재사용하고 HAL만 새로 쓰는 방향으로 본다.

### 7-1. 포팅하기 좋은 이유 [확인]

- ESC가 메모리에 매핑돼 있다. 주소는 `HPM_ESC_BASE = 0xF1700000`, 표준 ESC 레지스터는 오프셋 0x0부터, 프로세스 데이터 RAM은 0x1000부터다.
- SOES 3.2.1의 `soes/hal/xmc4`가 같은 구조다. `ESC_read`, `ESC_write`가 `ALevent`를 갱신하고 `memcpy`하는 방식이라 가장 가까운 참고가 된다.
- `hpm_esc_drv.h`, `hpm_esc_drv.c`는 SSC와 무관해서 초기화에 그대로 쓸 수 있다.
- 레지스터 정의는 FMMU 8개, SyncManager 8개까지이고 시스템 시간은 64비트다. 실제 개수와 RAM 크기는 0x4~0x6을 읽어 확인한다.
- HPM6E00용 공개 SOES 포트는 검색에서 찾지 못했다.

### 7-2. HAL에서 할 일

| SOES 함수 | HPM6E00에서 할 일 |
|---|---|
| `ESC_init` | ESC 클럭, 핀, CTR 기능 지정, PHY 리셋, EEPROM 설정, 로딩 확인, 인터럽트 |
| `ESC_read` / `ESC_write` | `HPM_ESC_BASE + address` 접근, `ALevent`(0x220) 갱신 |
| `ESC_reset` | 0x41에 'R', 'E', 'S'를 차례로 씀. 드라이버의 `esc_pdi_reset()`이 같은 일을 함 |
| 인터럽트 | IRQ 133 PDI, 134 SYNC0, 135 SYNC1, 136 RESET |

**EEPROM 설정:** `esc_config_eeprom_and_clock()`에서 `eeprom_emulation = false`, AT24C32이므로 `eeprom_size_over_16kbit = true`.

첫 구동은 실제 EEPROM으로 하는 것을 권한다 [제안]. SOES의 EEPROM 에뮬레이션 처리(`esc_hw_eep.c`)를 처음부터 만들지 않아도 된다. 에뮬레이션은 나중에 내장 플래시로 추가할 수 있다.

### 7-3. 순서 [제안]

1. hpm6e00evk 보드 정의를 복사해 새 보드를 만들고 클럭, UART 로그, JTAG를 확인
2. PHY 리셋 후 두 포트의 링크 업 확인
3. ESC의 TYPE, FMMU 수, SyncManager 수를 읽어 접근 확인
4. 같은 핀을 I2C2로 바꿔 EEPROM에 SII를 쓰고 ESC로 되돌린 뒤 로딩 확인
5. SOES 폴링 방식으로 INIT → PREOP → SAFEOP → OP
6. SM 인터럽트, DC SYNC0 순으로 추가
7. ID 스위치와 LED로 간단한 PDO, 이후 CAN 게이트웨이 등

### 7-4. 확인할 것 [미확인]

- ESC 레지스터와 RAM에 바이트 단위나 비정렬 `memcpy`가 되는지. 안 되면 폭을 맞춘 복사 함수를 쓴다.
- ESC 영역이 캐시되지 않게 설정돼 있는지.
- 내장 PHY의 관리 주소와 `PHY_CFG0`의 오프셋 값. EVK 값(0, 1)은 외부 PHY 기준이다.
- SII 앞부분의 PDI 설정값. 온칩 버스 방식에 맞는 값을 레퍼런스 매뉴얼에서 확인한다. SSC 도구가 만들어 주던 SII와 ESI를 직접 준비해야 한다.
- mac에서 hpm_sdk 툴체인과 OpenOCD가 되는지. SSC 도구(Windows용으로 알고 있음)는 필요 없어졌다.
- 내장 플래시에 쓰는 동안 코드 실행이 멈추는지. 시간이 중요한 코드는 ILM에 두는 것을 검토한다.

### 7-5. 라이선스와 Vendor ID

- SOES는 GPLv2에 링크 예외가 붙은 라이선스다. 링크한 자기 코드까지 공개할 의무는 예외로 빠지지만, SOES 파일의 소스는 GPL 조건대로 공개할 수 있어야 한다. 회사 제품에 쓰면 따로 검토할 것.
- hpm_sdk는 BSD-3-Clause다.
- **개인 프로젝트인지 회사 프로젝트인지 아직 정하지 않았다.** 개인용이면 회사 Vendor ID를 쓰지 않는다.

**내장 플래시 설정 [확인]:** NOR 옵션 헤더 `0xfcf90002`, 셋째 워드 `0x1000`

**짝이 될 PC 쪽:** 사용자가 만들 예정인 Rust EtherCAT 마스터 `baram-ecat`

---

## 8. EasyEDA 연결

1. https://github.com/easyeda/easyeda-api-skill/releases/latest/download/easyeda-api-skill.zip 을 받아 `easyeda-api/`를 `~/.claude/skills/`에 둔다.
2. 그 폴더에서 `npm install`
3. EasyEDA Pro에 `run-api-gateway` 확장을 설치한다: https://jlcext.com/item/oshwhub-official/run-api-gateway
4. `curl http://localhost:49620/health` 로 연결을 확인한다. 포트는 49620~49629 중 하나다.

- 설명서(2026-12-14 커밋)에 mac 지원 여부는 적혀 있지 않다 [미확인].
- JLCPCB 블로그 사례: API에 오토라우터가 없었고, GND 연결 누락 6개를 넷리스트를 다시 읽고서야 찾았으며, 호출이 30초에 끊겼다. 그래서 **단계마다 넷리스트를 다시 읽어 6장과 대조**한다.

---

## 9. 발주 전 확인 목록

1. **HPM6E8YIGN1에 PHY가 들어 있는지** HPMicro나 대리점에 확인. PHY 가이드의 품번 목록에 없다.
2. CAN 단자와 플러그의 실제 폭. 단자 사이가 약 2 mm다.
3. RJ45의 핀과 고정 구멍 위치, USB-C, 앵글 커넥터 풋프린트
4. 앞쪽 나사 머리와 확장 헤더 사이가 약 1.0 mm (머리 지름 4.5 mm 가정)
5. JLCPCB 조립 방식. Economic은 단면만 되고 6층까지다. 층수는 6층 권장 [제안].
6. MCU 뒷면에 0402 디커플링 패드 4~6개를 비워 둘지
7. 발열. 데이터시트의 BGA196 θJA가 비어 있다.

**완료 판정에 쓸 것:** 링크 업, SII 읽기, OP 진입, 장시간 통신의 lost frame과 CRC 오류 수, SYNC0 지터. 기준값은 정하지 않았다.

---

## 10. v1에서 바로잡은 것

- **ESC EEPROM 핀은 있다.** v1은 BGA196에 없다고 했지만 PD02(SCL), PD03(SDA)에 ESC0 기능이 있고 볼도 나와 있다.
- CAN과 디버그 핀의 겹침은 해결했다. MCAN4~7을 쓴다.
- LCD용 RGB 컨트롤러는 핀 정의에서 찾지 못했다. LCD를 다시 넣는다면 SPI나 8080 방식을 본다.
- SSC는 더 이상 전제가 아니다.

---

## 11. 정해지지 않은 것

- 보드와 저장소 이름. 사용자가 `baram-ecat`을 제안했다. 만들 예정인 PC용 EtherCAT 마스터와 이름이 같아서, 보드는 `BARAM-ECAT-H6E`(저장소 `baram-ecat-h6e`)로 구분하는 안을 냈다 [제안]
- 저장소 위치
- 개인용인지 회사용인지 (Vendor ID, 라이선스)
- 확장 헤더의 전원 핀 배열과 1번 핀 위치
- CFG 스위치의 용도

---

## 12. 사용자 작업 방식

- 하드웨어 전문 개발자다. 기초 설명은 필요 없다. 문서와 대화는 한국어.
- 대칭과 정렬을 중요하게 본다.
- 블록도는 SVG, draw.io 스타일: 흰 배경, 검은 1.5 px 테두리, 파스텔 채움(#e1d5e7, #dae8fc, #ffe6cc, #fff2cc, 빈칸 #ffffff), 구분선은 빨간 점선, Helvetica/Arial 14~15 px. 선이 겹치거나 라벨과 박스를 가로지르지 않게 한다.
- 3D는 먼저 뷰어로만 보여 주고, 출력 파일은 지시할 때 만든다.

---

## 13. 자료

- HPM6E00 데이터시트 Rev0.10: https://www.hpmicro.com/Public/Uploads/uploadfile/files/20250414/HPM6E00DSV010.pdf
- 내장 플래시와 MII PHY 가이드 v1.1: https://www.hpmicro.com/Public/Uploads/uploadfile/files/20250527/HPM6E00xilieMCUpianneiFlashjiMIIPHYshiyongzhinanv1.1.pdf
- hpm_sdk: https://github.com/hpmicro/hpm_sdk (볼 곳: `drivers/inc/hpm_esc_drv.h`, `soc/HPM6E00/ip/hpm_esc_regs.h`, `samples/ethercat/port/hpm_ecat_hw.c`)
- SOES: https://github.com/OpenEtherCATsociety/SOES (볼 곳: `soes/hal/xmc4`)
- EasyEDA API 스킬: https://github.com/easyeda/easyeda-api-skill
- JLCPCB 사례: https://jlcpcb.com/blog/claude-code-pcb-design
- 참고 보드 (HPM6E8Y FOC): https://github.com/52Violet1314/HPM6E8Y_FOC
- JLCPCB 조립 조건: https://jlcpcb.com/capabilities/pcb-assembly-capabilities
