# BARAM-ECAT-H6E

HPM6E8Y 한 칩으로 만든 소형 EtherCAT 슬레이브 개발보드입니다. EtherCAT 컨트롤러와 100M 이더넷 PHY 2개가 MCU 안에 있어, 외부 PHY 없이 RJ45 두 개로 IN/OUT 을 연결합니다. CAN-FD 4채널과 IO 68개도 함께 나와 있습니다.

<img src="docs/images/board-3d.png" width="760" alt="BARAM-ECAT-H6E R1.0 3D 모습. 왼쪽 RJ45 두 개와 USB-C 두 개, 가운데 MCU, 오른쪽 CAN 나사 단자 네 개, 위아래 2×20 확장 헤더">

> **현재 상태:** 하드웨어 R1.0 설계와 생산 파일까지 끝났습니다. 아직 제작해서 동작을 확인하지 않았고, 펌웨어도 없습니다.

## 프로젝트 개요

- **일반 용도의 EtherCAT 개발보드.** 특정 모터나 센서에 묶지 않고, 남는 MCU 핀을 확장 헤더로 최대한 꺼냈습니다.
- **슬레이브 스택은 SOES 를 포팅할 예정입니다.** Beckhoff SSC 는 쓰지 않습니다.
- **AI 와 함께 설계했습니다.** Claude Code 를 EasyEDA Pro 에 연결해 회로도, 배치, 배선, 검사를 진행했습니다. 그때 쓴 스크립트가 [`tools/easyeda`](tools/easyeda/README.md) 에 있습니다.
- **JLCPCB 에서 저렴하게 만드는 것을 기준으로 했습니다.** 부품은 모두 JLCPCB 재고품이고 윗면에만 있습니다.

## 주요 사양

| 항목 | 내용 |
|---|---|
| MCU | HPM6E8YIGN1 (RISC-V 듀얼 코어 600 MHz, 내장 플래시 4 MB, BGA196) |
| EtherCAT | RJ45 ×2 (P0 IN, P1 OUT), 100BASE-TX, MCU 내장 PHY |
| ESC EEPROM | AT24C32 |
| CAN-FD | 4채널, TCAN1044V, 채널별 TVS 와 120 Ω 종단 스위치, 비절연 |
| USB | USB-C ×2: USB 2.0 High-Speed(USB0), USB-UART(CH343P) |
| 저장용 플래시 | W25Q128JV 16 MB (SPI7, 4선) |
| 확장 | 2×20 헤더 ×2 (IO 68개), QWIIC ×2 |
| 디버그 | JTAG 10핀 (UART0 포함) |
| 스위치·버튼 | ID·CFG 4비트 스위치, RESET·BOOT·USER 버튼 |
| 전원 | USB-C 5 V (두 포트 중 아무 쪽이나, 동시 연결 가능) |
| 기판 | 90 × 68.58 mm, 4층, 1.6 mm, M3 홀 4개 (간격 84 × 62.58 mm) |

## MCU: HPM6E8YIGN1

HPMicro 가 2025년 1월 CES 에서 [발표한](https://www.hpmicro.com/en/about-oar/news/company-news/260) HPM6E8Y 시리즈입니다. HPM6E00 계열 가운데 이더넷 PHY 와 플래시를 함께 넣은 제품입니다.

| 항목 | MCU 사양 | 이 보드에서 |
|---|---|---|
| CPU | RISC-V(RV32-IMAFDCBP) 듀얼 코어 600 MHz, 배정밀도 FPU, DSP | 24 MHz 크리스털 |
| 캐시·로컬 메모리 | 코어마다 L1 명령/데이터 캐시 32 KB씩, ILM/DLM 256 KB씩 | |
| SRAM | 총 2080 KB (ILM/DLM 포함) | |
| 플래시 | 내장 4 MB | 부팅과 프로그램용. 저장용 16 MB 는 별도 |
| EtherCAT | 슬레이브 컨트롤러(ESC) 3포트 | 2포트 (P0 IN, P1 OUT) |
| 이더넷 | 100M PHY 2개 내장, 기가비트 TSN 스위치(외부 3 + 내부 1포트), 기가비트 MAC 1개 | 100M RJ45 2개. 기가비트는 배선하지 않음 |
| USB | USB 2.0 OTG 1개, HS PHY 내장 | USB-C (USB) |
| CAN-FD | 8개 | 4채널 온보드 (MCAN4~7) |
| UART / SPI / I2C | 17 / 8 / 8개 | 확장 헤더, JTAG, DBG, QWIIC |
| ADC | 16비트 2 MSPS 4개 (12비트 4 MSPS 설정 가능) | EXT-L 의 24핀 |
| 모터 제어 | 고해상도 PWM(100 ps) 4×8채널, 엔코더 입력(QEI)·출력(QEO)·시리얼 엔코더(SEI) 각 4개, 리졸버(RDC) 2개, SDM 2×4채널 | 확장 헤더에 PWM0·1·3, QEI0, SEI0~3, RDC1 의 일부 신호 |
| 연산 가속 | FFT/FIR 가속기(FFA), 프로그래머블 로직(PLB) | |
| 보안 | AES-128/256, SHA-256, 난수 발생기, 보안 부팅 | |
| GPIO | 148개 (BGA196, 내장 PHY 가 쓰는 12개 포함) | 확장 헤더 68개 |
| 동작 온도 | -40 ~ 105 °C (주변 온도) | MCU 기준. 보드는 다른 부품에 따라 달라짐 |

출처: [HPM6E00 데이터시트 Rev0.10](https://www.hpmicro.com/Public/Uploads/uploadfile/files/20250414/HPM6E00DSV010.pdf) (중국어)

## 블록도

<a href="docs/images/block.svg"><img src="docs/images/block.svg" width="900" alt="BARAM-ECAT-H6E 블록도. HPM6E8Y 를 중심으로 왼쪽에 RJ45, USB-C, JTAG, 오른쪽에 CAN-FD, 플래시, EEPROM, QWIIC, 위아래에 확장 헤더, 맨 아래에 전원 흐름"></a>

## 커넥터 핀맵

<a href="docs/images/pinout.svg"><img src="docs/images/pinout.svg" width="1000" alt="BARAM-ECAT-H6E R1.0 커넥터 핀맵. 위쪽 JTAG 와 EXT-R, 아래쪽 EXT-L, 오른쪽 CAN1~4, 안쪽 QWIIC 의 핀 번호와 신호 이름"></a>

<table>
<tr><th>JTAG (1.25 mm 10핀)</th><th>CAN1~4 (3.5 mm 나사 단자)</th><th>QWIIC (JST SH 4핀)</th></tr>
<tr valign="top"><td>

| 핀 | 신호 |
|---|---|
| 1 | 3V3 |
| 2 | TDO |
| 3 | TDI |
| 4 | TCK |
| 5 | TMS |
| 6 | TRST |
| 7 | RX (UART0, PA01) |
| 8 | TX (UART0, PA00) |
| 9, 10 | GND |

</td><td>

| 핀 | 신호 |
|---|---|
| 1 | CANH (H) |
| 2 | CANL (L) |
| 3 | GND (G) |

| 채널 | 컨트롤러 | TX / RX / STB |
|---|---|---|
| CAN1 | MCAN5 | PD21 / PD20 / PD19 |
| CAN2 | MCAN4 | PD16 / PD17 / PD18 |
| CAN3 | MCAN7 | PC31 / PC30 / PC29 |
| CAN4 | MCAN6 | PC24 / PC25 / PC26 |

</td><td>

| 핀 | 신호 |
|---|---|
| 1 | GND |
| 2 | 3V3 |
| 3 | SDA (I2C5, PD28) |
| 4 | SCL (I2C5, PD29) |

</td></tr>
</table>

JTAG 의 `RX`/`TX` 는 이 보드 기준입니다. `TX` 가 MCU 출력입니다.

### 확장 헤더 EXT-L, EXT-R

2.54 mm 2×20 헤더 두 개이고 간격이 63.5 mm(25칸)라, 2.54 mm 만능기판을 양쪽에 걸쳐 꽂을 수 있습니다. 1번은 5V, 2번은 3V3, 3·4·39·40번은 GND 이고 나머지 34핀씩이 IO 입니다. 보드 바텀 실크에는 핀 이름이 P 를 뺀 모양(PF10 → F10)으로 적혀 있습니다.

- IO 는 **3.3 V 전용**입니다.
- 5V 핀은 출력이자 입력이고, 헤더 쪽에는 보호 회로가 없습니다.
- 보드에서 이미 쓰는 **MCAN4~7, SPI7, I2C5, UART0, UART14** 도 표에 나옵니다. 같은 장치를 온보드와 동시에 쓸 수 없습니다.

표는 헤더 핀 줄 모양 그대로이며, 기능은 주로 쓰는 것만 적었습니다.

<details>
<summary><b>EXT-L (CN10, 보드 아래쪽) 핀 기능</b></summary>

<!-- EXT-L -->

| 기능 | 이름 | 핀 | 핀 | 이름 | 기능 |
|---:|---:|:---:|:---:|:---|:---|
| 전원 | **5V** | 1 | 2 | **3V3** | 전원 |
|  | **GND** | 3 | 4 | **GND** |  |
| MCAN7_TXD, PWM3_P_7, SPI7_DAT3, UART15_TXD | **PF31** | 5 | 6 | **PF30** | MCAN7_RXD, PWM3_P_6, SPI7_DAT2, UART15_RXD |
| I2C5_SDA, PWM3_P_4, SPI7_MISO, UART15_CTS | **PF28** | 7 | 8 | **PF29** | I2C5_SCL, MCAN7_STBY, PWM3_P_5, SPI7_MOSI, UART15_DE, UART15_RTS |
| SYNC1, ADC2/3_IN03, MCAN5_RXD, SPI6_SCLK | **PF20** | 9 | 10 | **PF21** | LATCH0, ADC2/3_IN02, MCAN5_TXD, SPI6_CS_0 |
| PWM3_P_3, SPI7_CS_0, UART14_CTS | **PF27** | 11 | 12 | **PF26** | MCAN6_STBY, PWM3_P_2, SPI7_SCLK, UART14_DE, UART14_RTS |
| ADC2/3_IN13, I2C6_SDA | **PF19** | 13 | 14 | **PF18** | SYNC0, ADC2/3_IN11, I2C6_SCL |
| ADC2/3_IN15, I2C7_SCL, SPI6_MOSI, UART13_TXD | **PF23** | 15 | 16 | **PF22** | LATCH1, ADC2/3_IN14, I2C7_SDA, SPI6_MISO, UART13_RXD |
| ADC2/3_IN12, MCAN4_RXD, UART12_RXD | **PF17** | 17 | 18 | **PF16** | ADC2/3_IN08, MCAN4_TXD, UART12_TXD |
| ADC0/1_IN03, MCAN1_RXD, SEI0_CK, SPI5_SCLK | **PF04** | 19 | 20 | **PF05** | ADC0/1_IN02, MCAN1_TXD, SPI5_CS_0 |
| ADC0/1_IN07, MCAN3_TXD, SEI3_TX, UART11_TXD | **PF15** | 21 | 22 | **PF14** | ADC0/1_IN06, MCAN3_RXD, SEI3_RX, UART11_RXD |
| ADC0/1_IN01, SPI4_SCLK | **PF10** | 23 | 24 | **PF11** | ADC0/1_IN00, SEI2_CK, SPI4_CS_0 |
| ADC0/1_IN13, I2C2_SDA, SEI1_CK | **PF03** | 25 | 26 | **PF02** | ADC0/1_IN11, I2C2_SCL |
| ADC0/1_IN08, MCAN0_TXD, SEI1_TX, UART8_TXD | **PF00** | 27 | 28 | **PF01** | ADC0/1_IN12, MCAN0_RXD, SEI1_RX, UART8_RXD |
| ADC0/1_IN09, I2C0_SDA, MCAN2_RXD, SEI2_RX, UART10_RXD | **PF09** | 29 | 30 | **PF08** | ADC0/1_IN10, I2C0_SCL, MCAN2_TXD, SEI2_TX, UART10_TXD |
| ADC0/1_IN05, I2C1_SDA, SEI3_CK, SPI4_MISO | **PF12** | 31 | 32 | **PF13** | ADC0/1_IN04, I2C1_SCL, SPI4_MOSI |
| ADC0/1_IN14, I2C3_SDA, SEI0_RX, SPI5_MISO, UART9_RXD | **PF06** | 33 | 34 | **PF07** | ADC0/1_IN15, I2C3_SCL, SEI0_TX, SPI5_MOSI, UART9_TXD |
| DAO_LN, MCAN1_TXD, PWM0_P_5, QEI0_Z, SEI0_DE, SPI1_CS_0, UART1_DE, UART1_RTS | **PE05** | 35 | 36 | **PE04** | DAO_RN, MCAN1_RXD, PWM0_P_4, QEI0_H0, RDC1_PWM_P, SEI0_CK, SPI1_SCLK, UART1_CTS |
| I2C4_SDA, MCAN6_RXD, PWM3_P_1, SPI7_CS_1, UART14_RXD | **PF25** | 37 | 38 | **PE03** | I2C2_SDA, MCAN1_STBY, PWM0_P_3, QEI0_F, RDC1_PWM_N, SEI1_CK, SPI0_CS_3, UART0_CTS |
|  | **GND** | 39 | 40 | **GND** |  |

<!-- /EXT-L -->

</details>

<details>
<summary><b>EXT-R (CN11, 보드 위쪽) 핀 기능</b></summary>

<!-- EXT-R -->

| 기능 | 이름 | 핀 | 핀 | 이름 | 기능 |
|---:|---:|:---:|:---:|:---|:---|
| 전원 | **5V** | 1 | 2 | **3V3** | 전원 |
|  | **GND** | 3 | 4 | **GND** |  |
| MCAN0_TXD, PWM0_P_0, SEI1_TX, UART8_TXD | **PB00** | 5 | 6 | **PB01** | MCAN0_RXD, PWM0_P_1, SEI1_RX, UART8_RXD |
| I2C2_SCL, MCAN0_STBY, PWM0_P_2, QEI0_H1, SEI1_DE, UART8_DE, UART8_RTS | **PB02** | 7 | 8 | **PB03** | I2C2_SDA, MCAN1_STBY, PWM0_P_3, QEI0_F, SEI1_CK, SPI4_CS_3, UART8_CTS |
| MCAN1_RXD, PWM0_P_4, QEI0_H0, SEI0_CK, SPI5_SCLK, UART9_CTS | **PB04** | 9 | 10 | **PB05** | MCAN1_TXD, PWM0_P_5, QEI0_Z, SEI0_DE, SPI5_CS_0, UART9_DE, UART9_RTS |
| I2C0_SDA, MCAN2_RXD, PWM1_P_1, SEI2_RX, SPI4_CS_1, UART10_RXD | **PB09** | 11 | 12 | **PB08** | I2C0_SCL, MCAN2_TXD, PWM1_P_0, SEI2_TX, SPI4_CS_2, UART10_TXD |
| I2C3_SCL, PWM0_P_7, QEI0_A, SEI0_TX, SPI5_MOSI, UART9_TXD | **PB07** | 13 | 14 | **PB06** | I2C3_SDA, PWM0_P_6, QEI0_B, SEI0_RX, SPI5_MISO, UART9_RXD |
| MCAN0_RXD, UART0_RXD | **PC01** | 15 | 16 | **PC00** | MCAN0_TXD, UART0_TXD |
| SPI1_CS_0 | **PC11** | 17 | 18 | **PC10** | SPI1_SCLK |
| I2C2_SDA | **PC03** | 19 | 20 | **PC02** | I2C2_SCL |
| I2C1_SCL, SPI1_MOSI | **PC13** | 21 | 22 | **PC12** | I2C1_SDA, SEI2_CK, SPI1_MISO |
| MCAN1_TXD, SPI0_CS_0 | **PC05** | 23 | 24 | **PC04** | MCAN1_RXD, SEI0_CK, SPI0_SCLK |
| I2C0_SCL, MCAN2_TXD, UART2_TXD | **PC08** | 25 | 26 | **PC09** | I2C0_SDA, MCAN2_RXD, UART2_RXD |
| I2C3_SCL, SEI0_TX, SPI0_MOSI, UART1_TXD | **PC07** | 27 | 28 | **PC06** | I2C3_SDA, SEI0_RX, SPI0_MISO, UART1_RXD |
| MCAN3_TXD, SEI2_TX, UART3_TXD | **PC15** | 29 | 30 | **PC14** | MCAN3_RXD, SEI2_RX, UART3_RXD |
| I2C6_SDA | **PC19** | 31 | 32 | **PC18** | I2C6_SCL |
| MCAN4_RXD, UART4_RXD | **PC17** | 33 | 34 | **PC16** | MCAN4_TXD, UART4_TXD |
| MCAN5_TXD, SPI3_CS_0 | **PC21** | 35 | 36 | **PC20** | MCAN5_RXD, SEI1_CK, SPI3_SCLK |
| I2C7_SCL, SEI1_TX, SPI3_MOSI, UART5_TXD | **PC23** | 37 | 38 | **PC22** | I2C7_SDA, SEI1_RX, SPI3_MISO, UART5_RXD |
|  | **GND** | 39 | 40 | **GND** |  |

<!-- /EXT-R -->

</details>

## 스위치, 버튼, LED

| 이름 | 핀 | 동작 |
|---|---|---|
| RESET | RSTN | MCU 리셋 |
| BOOT | PA02 (BOOT_MODE0) | 누른 채 리셋하면 ISP 부팅 |
| USER | PA09 | 누르면 LOW |
| ID 1~4 | PD04~PD07 | ON = LOW |
| CFG 1~4 | PD08~PD11 | ON = LOW |
| 120R (CAN 채널별) | - | CAN 종단 저항 120 Ω 연결 |
| PWR | - | 3.3 V 전원 (녹색) |
| U0, U1 | PD30, PD31 | 사용자 LED (황색), HIGH 에서 켜짐 |
| RUN, ERR | PE01, PE02 | EtherCAT 상태 (녹색, 적색), HIGH 에서 켜짐 |

## 부팅과 시리얼

| 하고 싶은 것 | 방법 |
|---|---|
| 일반 실행 | 버튼을 누르지 않고 전원을 켜면 내장 플래시에서 부팅 |
| ISP 다운로드 | BOOT 를 누른 채 RESET → USB 포트(USB0) 또는 JTAG 커넥터의 UART0 |
| 시리얼 로그 | DBG 포트 (CH343P → UART14: TX PB24, RX PB25) |
| JTAG 디버깅 | JTAG 커넥터. 같은 커넥터의 7·8번으로 UART0 도 함께 사용 |

DBG 포트로는 ISP 를 할 수 없습니다. 부트롬이 쓰는 UART 는 UART0 이고, DBG 포트는 UART14 에 연결되어 있습니다.

## 보드 윗면과 아랫면

<img src="docs/images/board-top.png" width="760" alt="BARAM-ECAT-H6E R1.0 윗면 3D 모습">

아랫면에는 부품이 없고, 확장 헤더와 JTAG, QWIIC 의 핀 이름이 있습니다. 뒤집어 본 모습이라 좌우가 윗면과 반대입니다.

<img src="docs/images/board-bottom.png" width="760" alt="BARAM-ECAT-H6E R1.0 아랫면 3D 모습. 위쪽 EXT-R 과 JTAG, 아래쪽 EXT-L, 오른쪽 QWIIC 두 개의 핀 이름이 인쇄되어 있음">

## SoM: BARAM-H6E-SOM

MCU 와 플래시, EEPROM 만 따로 뗀 작은 모듈입니다. 커넥터 두 개로 캐리어 보드에 꽂아 씁니다. 설계와 생산 파일까지 끝났고, 아직 제작하지 않았습니다.

왼쪽이 부품이 있는 윗면, 오른쪽이 아랫면입니다. 캐리어에는 뒤집어 꽂으므로 꽂은 뒤에는 아랫면이 보입니다.

<img src="docs/images/som-top.png" width="400" alt="BARAM-H6E-SOM 윗면(부품 면) 3D 모습. 위아래에 80핀 커넥터 J1, J2, 가운데에 MCU, 왼쪽에 플래시와 EEPROM, 오른쪽에 크리스털"> <img src="docs/images/som-bottom.png" width="400" alt="BARAM-H6E-SOM 아랫면 3D 모습. 가운데에 로고와 보드 이름, 사양이 인쇄되어 있고, 왼쪽 위에 방향 표시 삼각형, 오른쪽에 JTAG 패드">

| 항목 | 내용 |
|---|---|
| MCU | HPM6E8YIGN1 (RISC-V 듀얼 코어 600 MHz, 내장 플래시 4 MB, BGA196) |
| 저장용 플래시 | W25Q128JV 16 MB (SPI7, 4선) |
| ESC EEPROM | AT24C32 |
| 클럭 | 24 MHz 크리스털 |
| 커넥터 | DF40C-80DP-0.4V(51) ×2 (0.4 mm 80핀). 신호 126, GND 28, 3.3 V 6핀 |
| 캐리어 쪽 커넥터 | DF40HC(3.0)-80DS-0.4V(51) ×2, 보드 간격 3.0 mm |
| 이더넷 / USB | 100BASE-TX PHY 2포트 신호, USB 2.0 High-Speed 1개 |
| IO | 위 보드의 확장 헤더와 같은 GPIO 68개. 그 밖에 CAN 4채널, UART 2개, I2C 1개, 스위치·LED 용 GPIO |
| 디버그 | JTAG (커넥터, 아랫면 1.27 mm 2×5 패드) |
| 전원 | 3.3 V 하나만 공급. 코어 전원은 MCU 내장 DCDC 로 만듦. 소비 전류는 아직 재지 않음 |
| 부팅 | BOOT_MODE0·1 을 SoM 에서 풀다운. 그대로 두면 내장 플래시로 부팅 |
| 기판 | 35 × 30 mm, 6층, 1.6 mm, 부품은 한 면에만. M2 홀 4개 (간격 30.2 × 25.2 mm) |

<a href="docs/images/som-block.svg"><img src="docs/images/som-block.svg" width="900" alt="BARAM-H6E-SOM 블록도. 가운데 HPM6E8Y 와 플래시, EEPROM, 크리스털, 왼쪽 J1 과 오른쪽 J2 를 거쳐 캐리어 보드로 나가는 신호, 아래에 JTAG 패드와 전원 흐름"></a>

<a href="docs/images/som-pinout.svg"><img src="docs/images/som-pinout.svg" width="1000" alt="BARAM-H6E-SOM R1.0 핀맵. 왼쪽 J1 과 오른쪽 J2 의 80핀씩, 가운데에 부품 면과 아랫면 그림, 아래에 JTAG 패드 J3"></a>

- **캐리어에 있어야 하는 것:** 3.3 V 전원, 트랜스포머가 들어 있는 RJ45, USB 커넥터, CAN 트랜시버, 리셋·부팅 버튼. I2C5(QWIIC)와 USER 버튼의 풀업도 SoM 에는 없습니다.
- **핀 번호는 SoM 쪽 커넥터 기준입니다.** SoM 이 뒤집혀 꽂히므로 캐리어 소켓의 번호와 다를 수 있습니다. 캐리어를 그릴 때 소켓 풋프린트로 확인하세요.
- IO 는 **3.3 V 전용**입니다. GPIO 의 핀 기능은 위 [확장 헤더 표](#확장-헤더-ext-l-ext-r)에서 MCU 핀 이름으로 찾을 수 있습니다.
- 생산 파일은 [`hardware/production/BARAM-H6E-SOM`](hardware/production/BARAM-H6E-SOM) 에 있습니다. 적층은 **JLC06161H-3313** 을 고릅니다. 설계 기준과 남은 확인 항목은 [`docs/som.md`](docs/som.md) 에 있습니다.

## 캐리어: BARAM-H6E-MINI

위 SoM 을 꽂아 쓰는 작은 보드입니다. EtherCAT 2포트, USB, CAN 1채널만 남기고 줄였습니다. 설계와 생산 파일까지 끝났고, 아직 제작하지 않았습니다.

<img src="docs/images/mini-som-3d.png" width="760" alt="BARAM-H6E-MINI 에 BARAM-H6E-SOM 을 꽂은 3D 모습. 왼쪽 CAN 나사 단자와 USB-C, 가운데 SoM, 오른쪽 RJ45 두 개, 위아래 1×14 확장 헤더">

SoM 은 부품 면이 아래로 가게 뒤집어 꽂습니다. 아래는 꽂기 전에 SoM 을 세워 본 모습입니다. 두 그림 모두 3D 모델로 그린 것이고, SoM 을 고정하는 M2 서포트와 나사는 빠져 있습니다.

<img src="docs/images/mini-som-open.png" width="760" alt="SoM 을 꽂기 전 3D 모습. SoM 을 덮개처럼 세워 부품 면의 MCU 와 커넥터 J1, J2 가 보이고, 아래 MINI 에 짝이 되는 소켓 두 개가 있음">

SoM 을 뺀 보드의 윗면과 아랫면입니다. 확장 헤더와 JTAG 의 핀 이름은 아랫면에 있습니다.

<img src="docs/images/mini-top.png" width="760" alt="BARAM-H6E-MINI 윗면 3D 모습. 왼쪽 위에 BTN 버튼, 그 아래로 CAN, U0·U1 LED, USB-C, 가운데 SoM 소켓 J1, J2, 오른쪽 RJ45 두 개, 오른쪽 아래에 RESET·BOOT 버튼과 PWR·RUN·ERR LED">

<img src="docs/images/mini-bottom.png" width="760" alt="BARAM-H6E-MINI 아랫면 3D 모습. 위아래 확장 헤더와 JTAG 의 핀 이름이 인쇄되어 있고 부품은 없음">

| 항목 | 내용 |
|---|---|
| MCU | BARAM-H6E-SOM 을 꽂음 (DF40HC(3.0)-80DS-0.4V(51) 소켓 ×2, 보드 간격 3.0 mm) |
| EtherCAT | RJ45 ×2 (P0 IN, P1 OUT), 100BASE-TX |
| CAN-FD | 1채널(MCAN5), TCAN1044V, TVS 와 120 Ω 종단 스위치, 비절연 |
| USB | USB-C ×1: USB 2.0 High-Speed(USB0), 전원 겸용 |
| 확장 | 2.54 mm 1×14 헤더 ×2 (신호 22개: SPI ×2, UART ×2, I2C ×1, ADC, PWM). 두 줄 사이 45.72 mm |
| 디버그 | JTAG 10핀 (UART0 포함) |
| 버튼 | RESET, BOOT, 사용자 버튼 BTN(PA09, 누르면 LOW) |
| LED | PWR, RUN, ERR, 사용자 LED U0(PD30)·U1(PD31) (녹색, HIGH 에서 켜짐) |
| 전원 | USB-C 5 V, 3.3 V DC-DC(TLV62569). 확장 헤더의 5V 는 **출력 전용** |
| 기판 | 79.6 × 48.5 mm, 2층, 1.6 mm, 부품은 윗면에만. M3 홀 4개 (간격 73.6 × 42.5 mm), SoM 고정용 M2 홀 4개 |

<a href="docs/images/mini-block.svg"><img src="docs/images/mini-block.svg" width="900" alt="BARAM-H6E-MINI 블록도. 가운데 SoM, 왼쪽에 CAN1 단자와 트랜시버, USB-C, JTAG, 버튼, 오른쪽에 RJ45 두 개와 LED, 위아래에 1×14 확장 헤더, 맨 아래에 전원 흐름"></a>

<a href="docs/images/mini-pinout.svg"><img src="docs/images/mini-pinout.svg" width="1000" alt="BARAM-H6E-MINI R1.0 핀맵. 위에 EXT-R 과 JTAG, 아래에 EXT-L, 왼쪽에 유저 버튼, CAN1 단자, 유저 LED, USB-C, 오른쪽에 RJ45 두 개, 가운데에 SoM 자리"></a>

- **확장 헤더로 5 V 를 넣지 마세요.** 위 개발보드와 달리 역전류 차단 회로가 없어, USB 를 꽂은 채 넣으면 두 전원이 부딪힙니다.
- IO 는 **3.3 V 전용**입니다. SPI5 네 핀(EXT-L 7~10번)은 ADC 로도 쓸 수 있습니다. 그 밖의 핀 기능은 위 [확장 헤더 표](#확장-헤더-ext-l-ext-r)에서 MCU 핀 이름으로 찾을 수 있습니다.
- 윗면 실크의 `EX-R`, `EX-L` 은 여기와 아랫면 실크의 EXT-R, EXT-L 입니다.
- SoM 은 윗면의 흰 삼각형끼리 같은 구석에 오게 꽂습니다.
- 생산 파일은 [`hardware/production/BARAM-H6E-MINI`](hardware/production/BARAM-H6E-MINI) 에 있습니다. SoM 소켓의 핀 간격이 0.4 mm 라 표면 처리는 **ENIG** 를 권합니다. 설계 기준은 [`docs/mini.md`](docs/mini.md) 에 있습니다.

## 생산 파일

[`hardware/production/BARAM-ECAT-H6E`](hardware/production/BARAM-ECAT-H6E) 에 JLCPCB 주문용 거버, BOM, 부품 좌표(CPL)가 있습니다. 부품은 45종 165개입니다.

- 4층, 1.6 mm. 이더넷과 USB 배선 폭은 적층 **JLC04161H-7628** 기준이므로 주문할 때 Specify Stackup 에서 이것을 고릅니다.
- 비아는 모두 지름 0.45 mm, 구멍 0.2 mm 관통입니다.
- 거버에서 넷 190개의 연결과 단락을 검사했습니다. 실물 검증은 아직입니다.

## 폴더

| 위치 | 내용 |
|---|---|
| [`hardware/BARAM-ECAT-H6E`](hardware/BARAM-ECAT-H6E) | EasyEDA Pro 프로젝트 (회로도 7페이지, PCB). SoM(회로도 3페이지)과 MINI(회로도 4페이지)의 PCB 도 같은 프로젝트에 있음 |
| [`hardware/production`](hardware/production) | 거버, BOM, CPL (보드별 폴더) |
| [`docs/STATUS.md`](docs/STATUS.md) | 진행 상태, 회로·배선 기준, 남은 확인 항목 |
| [`docs/som.md`](docs/som.md) | SoM 설계 기준과 상태 |
| [`docs/mini.md`](docs/mini.md) | MINI 캐리어 설계 기준과 상태 |
| [`docs/changes.md`](docs/changes.md) | 설계 중 바뀐 결정과 확장 핀 표 원본 |
| [`docs/ethercat-devboard-handoff-v2.md`](docs/ethercat-devboard-handoff-v2.md) | 처음 요구사항 문서 (바뀐 내용은 `changes.md` 가 우선) |
| [`tools/easyeda`](tools/easyeda/README.md) | 회로도·PCB 생성, 배선, 검사 스크립트 (SoM 은 [`tools/easyeda-som`](tools/easyeda-som), MINI 는 [`tools/easyeda-mini`](tools/easyeda-mini)) |

그림과 확장 헤더 표는 `python3 docs/images/gen_images.py` 로 다시 만듭니다.

## 라이선스

[MIT](LICENSE)
