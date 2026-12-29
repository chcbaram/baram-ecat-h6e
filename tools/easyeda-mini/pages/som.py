from sch import *
pg=Page('SOM',IDS['pages']['SOM'])
CONN=json.load(open(os.path.dirname(B)+'/easyeda-som/conn.json'))      # 핀 표의 원본은 SoM 쪽 하나다. 소켓을 0도로 놓으면 SoM 의 n번과 소켓의 n번이 만난다
# 이 보드가 쓰는 SoM 신호. 나머지는 NC(X)
EXT={'CN11':(('EXT_R33','C22','LCD RST'),('EXT_R16','C13','SPI1 MOSI'),('EXT_R12','C11','SPI1 CS'),('EXT_R17','C12','SPI1 MISO'),('EXT_R07','B08','LCD BL (PWM1_P0)'),('EXT_R13','C10','SPI1 SCLK'),
             ('EXT_R15','C02','LCD DC'),('EXT_R08','B07','PWM0_P7'),('EXT_R03','B03','PWM0_P3'),('UART14_RX','B25','UART14 RX'),('UART14_TX','B24','UART14 TX')),
     'CN10':(('EXT_L27','F13','ADC0/1 IN4'),('EXT_L22','F00','UART8 TX'),('EXT_L23','F01','UART8 RX'),('EXT_L28','F06','SPI5 MISO / ADC0/1 IN14'),('EXT_L29','F07','SPI5 MOSI / ADC0/1 IN15'),('EXT_L15','F05','SPI5 CS / ADC0/1'),('EXT_L14','F04','SPI5 SCLK / ADC0/1'),
             ('EXT_L17','F14','ADC0/1 IN6'),('EXT_L08','F19','ADC2/3 IN13'),('EXT_L02','F28','I2C5 SDA'),('EXT_L03','F29','I2C5 SCL'))}
USE=set('GND +3V3 USB0_VBUS USB0_DP USB0_DN CAN1_TX CAN1_RX CAN1_STB LED_RUN LED_ERR RSTN BOOT_MODE0 JTAG_TDO JTAG_TDI JTAG_TCK JTAG_TMS JTAG_TRST DBG_RX DBG_TX BTN_USER LED_USER0 LED_USER1'.split())
USE|={f'PHY{p}_{n}' for p in(0,1) for n in('TD_P','TD_N','RD_P','RD_N','LED0','LED1')}|{r[0] for v in EXT.values() for r in v}
def sock(cx,ref):
    cy=790; j=pg.comp('C2858577',ref,cx,cy); pg.text(cx-200,cy+250,ref,20)
    pg.text(cx-150,cy+252,'SoM 쪽 짝: DF40C-80DP-0.4V(51)  C294544, 보드 간격 3.0 mm',12)
    for n in range(1,81):
        net=CONN[ref][str(n)]
        if net in USE: pg.stub(j(n),net,'L' if n<=40 else 'R',60)
        else: pg.nc(j,n)
def hdr(cx,ref,title):
    cy=390; j=pg.comp('C22465874',ref,cx,cy); p=cx-20; g=cy-105
    pg.text(cx-200,cy+130,title,20)
    pg.wire(j(1),(p-20,cy+65),(p-20,cy+95)); pg.pwr('+5V',p-20,cy+95); pg.wire(j(2),(p-60,cy+55),(p-60,cy+95)); pg.pwr('+3V3',p-60,cy+95)
    pg.wire(j(3),(p-180,cy+45),(p-180,g)); pg.gnd(p-180,g)
    for t,y in(('5V',65),('3V3',55),('GND',45)): pg.text(cx+25,cy+y-3,t,8)
    for i,(net,pin,fn) in enumerate(EXT[ref]): pg.stub(j(i+4),net,'L',60); pg.text(cx+25,cy+35-10*i-3,f'{pin}   {fn}',8)
sock(420,'J1'); sock(1230,'J2'); hdr(420,'CN11','EXT-R'); hdr(1230,'CN10','EXT-L')
