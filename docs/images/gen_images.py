"""BARAM-ECAT-H6E README 그림 생성기.

    python3 docs/images/gen_images.py

pinout.svg(커넥터 핀맵), block.svg(블록도), som-pinout.svg(SoM 핀맵), som-block.svg(SoM 블록도), mini-pinout.svg(MINI 핀맵), mini-block.svg(MINI 블록도) 를 만들고 README.md 의 확장 헤더 표를 갱신한다.
확장 헤더 핀은 docs/changes.md 의 표를 그대로 읽는다. 커넥터 위치는 PCB 좌표(mm, 가로 화면)다.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
FONT = "Helvetica, Arial, 'Apple SD Gothic Neo', 'Malgun Gothic', sans-serif"
C = {"pwr": "#d64545", "gnd": "#3b3b3b", "io": "#2f6fd6", "adc": "#0f8a8a", "jtag": "#7a4fc9",
     "uart": "#2e9e5b", "can": "#c9741a", "i2c": "#b03a86"}

parts = []
add = parts.append


def text(x, y, s, size=14, weight="normal", anchor="start", fill="#222", rotate=None):
    tr = f' transform="rotate({rotate} {x:g} {y:g})"' if rotate is not None else ""
    add(f'<text x="{x:g}" y="{y:g}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" '
        f'text-anchor="{anchor}" fill="{fill}"{tr}>{s}</text>')


def rect(x, y, w, h, fill, stroke="none", rx=0, sw=1):
    add(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')


def path(pts, color="#9a9a9a", sw=1.3, extra=""):
    add('<path d="M' + "L".join(f"{x:g} {y:g}" for x, y in pts) + f'" stroke="{color}" stroke-width="{sw}" fill="none"{extra}/>')


def begin(w, h, title):
    parts.clear()
    add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
        f'aria-labelledby="t"><title id="t">{title}</title>')
    rect(0, 0, w, h, "#fff")


def save(name):
    add("</svg>")
    open(os.path.join(HERE, name), "w", encoding="utf-8").write("\n".join(parts) + "\n")
    print("ok", name)


def ext_pins():
    """{'L': {핀번호: (이름, 기능, 종류)}, 'R': ...}"""
    src = open(os.path.join(ROOT, "docs", "changes.md"), encoding="utf-8").read()
    out = {s: {"1": ("5V", "전원", "pwr"), "2": ("3V3", "전원", "pwr"),
               **{n: ("GND", "", "gnd") for n in ("3", "4", "39", "40")}} for s in "LR"}
    for side, pin, func, num in re.findall(r"^\| EXT_([LR])\d\d \| (P\w+) \| \w+ \| ([^|]*?) \| (\d+) \|", src, re.M):
        out[side][num] = (pin, func, "adc" if "ADC" in func else "io")
    assert all(len(v) == 40 for v in out.values()), {k: len(v) for k, v in out.items()}
    return out


# ------------------------------------------------------------------ 핀맵
def pinout(ext):
    W, H, BX, BY, S = 1400, 1330, 250, 336, 10
    BW, BH = 90 * S, 68.58 * S
    X = lambda mm: BX + mm * S
    Y = lambda mm: BY + mm * S

    def pin(x, y, r=4.5):
        rect(x - r, y - r, 2 * r, 2 * r, "#d9b54a", "#7a5d10")

    def vtag(x, y, num, label, kind, up=True, h=66, w=21):
        """세로 이름표. up: 번호 칸이 아래(보드 위쪽 커넥터)"""
        rect(x - w / 2, y, w, h, C[kind], rx=4)
        ny = y + h - 21 if up else y + 3
        rect(x - w / 2 + 2, ny, w - 4, 18, "#fff", rx=3)
        text(x, ny + 13, num, 11, "bold", "middle", C[kind])
        ly = y + (h - 21) / 2 if up else y + 21 + (h - 21) / 2
        text(x + 4, ly, label, 12, "bold", "middle", "#fff", rotate=-90)

    def tag(x, y, num, label, kind, w, h=22):
        rect(x, y - h / 2, w, h, C[kind], rx=4)
        rect(x + 3, y - h / 2 + 2, 18, h - 4, "#fff", rx=3)
        text(x + 12, y + 4, num, 11, "bold", "middle", C[kind])
        text(x + 28, y + 4.5, label, 13 if h > 18 else 11, "bold", "start", "#fff")

    begin(W, H, "BARAM-ECAT-H6E R1.0 커넥터 핀맵")
    text(40, 50, "BARAM-ECAT-H6E R1.0 — Connector Pinout", 26, "bold")
    text(40, 78, "보드 윗면, 가로 화면 기준 · 확장 헤더의 이름은 MCU 핀 이름 (보드 바텀 실크는 P 를 뺀 이름: PF10 → F10)", 15, fill="#555")

    rect(BX, BY, BW, BH, "#5b2a86", "#3d1b5c", 20, 2)
    for mx in (3, 87):
        for my in (3, 65.58):
            add(f'<circle cx="{X(mx):g}" cy="{Y(my):g}" r="22" fill="#c98a5a"/><circle cx="{X(mx):g}" cy="{Y(my):g}" r="14" fill="#fff"/>')

    # 보드 안쪽
    rect(X(41), Y(28.3), 120, 120, "#1d1d1d", rx=6)
    text(X(47), Y(34), "HPM6E8Y", 17, "bold", "middle", "#eee")
    text(X(47), Y(36), "RISC-V ×2", 12, "normal", "middle", "#aaa")
    for cx, sw, chip in ((38.2, "CFG", "FLASH"), (51.6, "ID", "EEPROM")):
        rect(X(cx) - 27, Y(9.6), 54, 58, "#2b2b2b", rx=3)
        for k in range(4):
            rect(X(cx) - 12, Y(9.6) + 6 + k * 12, 24, 8, "#c9a227", rx=1)
        text(X(cx), Y(17.3), sw, 13, "bold", "middle", "#fff")
        rect(X(cx) - 30, Y(19.4), 60, 36, "#1d1d1d", rx=3)
        text(X(cx), Y(19.4) + 22, chip, 11, "bold", "middle", "#ccc")
    for cx, n, col in ((39.6, "PWR", "#7fe07f"), (43.3, "U0", "#ffd84d"), (47, "U1", "#ffd84d"), (50.7, "ERR", "#ff6b6b"), (54.4, "RUN", "#7fe07f")):
        rect(X(cx) - 6, Y(50), 12, 22, col, rx=2)
        text(X(cx), Y(54), n, 12, "bold", "middle", "#fff")
    for cx, n in ((11.5, "RESET"), (18.5, "BOOT"), (25.5, "USER")):
        rect(X(cx) - 21, Y(65.1), 42, 32, "#d8cfc0", "#999", 4)
        add(f'<circle cx="{X(cx):g}" cy="{Y(66.7):g}" r="10" fill="#bfb4a2"/>')
        text(X(cx), Y(64.4), n, 12, "bold", "middle", "#fff")
    text(X(64.8), Y(34.3), "BARAM-ECAT-H6E", 26, "bold", "middle", "#fff", rotate=-90)
    text(X(64.8), Y(15), "R1.0", 16, "bold", "middle", "#fff", rotate=-90)

    # 왼쪽 변: RJ45, USB-C
    for cy, silk, t, d in ((25.2, "P0 IN", "RJ45 · P0 IN", ("EtherCAT 입력 (PHY0)", "1 TD+  2 TD−  3 RD+  6 RD−")),
                           (43.4, "P1 OUT", "RJ45 · P1 OUT", ("EtherCAT 출력 (PHY1)", "1 TD+  2 TD−  3 RD+  6 RD−"))):
        rect(X(-0.6), Y(cy) - 79, 218, 158, "#b9bcc2", "#777", 5)
        text(X(10.3), Y(cy) + 6, silk, 17, "bold", "middle", "#333")
        text(BX - 24, Y(cy) - 14, t, 16, "bold", "end")
        for k, s in enumerate(d):
            text(BX - 24, Y(cy) + 7 + k * 19, s, 13, "normal", "end", "#555")
    for cy, silk, t, d in ((11.1, "DBG", "USB-C · DBG", ("5V 입력 · CH343P", "USB-UART → UART14")),
                           (57.5, "USB", "USB-C · USB", ("5V 입력 · USB0", "USB 2.0 High-Speed"))):
        rect(X(-0.8), Y(cy) - 45, 84, 90, "#d5d7db", "#777", 10)
        text(X(3.4), Y(cy) + 5, silk, 14, "bold", "middle", "#333")
        text(BX - 24, Y(cy) - 14, t, 16, "bold", "end")
        for k, s in enumerate(d):
            text(BX - 24, Y(cy) + 7 + k * 19, s, 13, "normal", "end", "#555")

    # 확장 헤더 (이름표는 실제 핀 줄 순서 그대로: 짝수 줄이 위, 홀수 줄이 아래)
    for side, y_even, y_odd in (("R", 1.27, 3.81), ("L", 64.77, 67.31)):
        up = side == "R"
        y0 = BY - 22 - 136 if up else BY + BH + 22
        rect(X(30.1), Y(y_even) - 12.7, 508, 50.8, "#1d1d1d", rx=2)
        for n in range(1, 41):
            x = X(31.38 + (n - 1) // 2 * 2.54)
            odd = n % 2
            pin(x, Y(y_odd if odd else y_even))
            name, _, kind = ext[side][str(n)]
            if odd:
                path([(x, BY - 2), (x, BY - 22)] if up else [(x, BY + BH + 2), (x, BY + BH + 22)])
            vtag(x, y0 + (70 if odd else 0), str(n), name, kind, up)
        text(X(55.5), y0 - 14 if up else y0 + 160, f"EXT-{side} · 2.54 mm 2×20", 16, "bold", "middle")
        text(X(55.5), Y(7.8) if up else Y(62.4), f"EXT-{side}", 14, "bold", "middle", "#fff")
        add(f'<circle cx="{X(29.2):g}" cy="{Y(y_odd):g}" r="4.5" fill="#fff"/>')

    # JTAG (위쪽 변, 1번이 오른쪽)
    rect(X(12.6), Y(0.5), 152, 48, "#8d8a80", "#555", 3)
    jt = ("3V3 TDO TDI TCK TMS TRST RX TX GND GND").split()
    for i, s in enumerate(jt):
        x, tx = X(25.82 - 1.25 * i), X(26.6 - 2.3 * i)
        kind = {"3V3": "pwr", "GND": "gnd", "RX": "uart", "TX": "uart"}.get(s, "jtag")
        path([(x, Y(4.4)), (x, BY - 3), (tx, BY - 18), (tx, BY - 22)])
        rect(x - 3, Y(4.4), 6, 10, "#d9b54a", "#7a5d10")
        vtag(tx, BY - 88, str(i + 1), s, kind)
    text(X(16.2), BY - 122, "JTAG · 1.25 mm 10핀", 16, "bold", "middle")
    text(X(16.2), BY - 103, "RX·TX 는 이 보드 기준 (UART0)", 12, "normal", "middle", "#666")
    text(X(20.2), Y(7.4), "JTAG", 13, "bold", "middle", "#fff")
    add(f'<circle cx="{X(27.2):g}" cy="{Y(6.2):g}" r="4.5" fill="#fff"/>')

    # QWIIC (보드 안쪽 수직형, 1번이 아래)
    for y1, n in ((34.1, "QWIIC"), (48.9, "QWIIC")):
        rect(X(24.6), Y(y1 - 4.6), 36, 62, "#e6e0d2", "#999", 3)
        for i, (s, k) in enumerate((("GND", "gnd"), ("3V3", "pwr"), ("SDA", "i2c"), ("SCL", "i2c"))):
            py, ty = Y(y1 - i), Y(y1 - 1.5) + (1.5 - i) * 18
            rect(X(28.46) - 5, py - 2.5, 10, 5, "#d9b54a", "#7a5d10")
            path([(X(28.46) + 5, py), (X(30.4), ty)], "#d8c8ea")
            tag(X(30.4), ty, str(i + 1), s, k, 64, 16)
        text(X(33.6), Y(y1 - 1.5) - 42, n, 13, "bold", "middle", "#fff")
        add(f'<circle cx="{X(28.46):g}" cy="{Y(y1 + 1.4):g}" r="4" fill="#fff"/>')

    # CAN (오른쪽 변, 1번 H 가 아래)
    for ch, y1, mcan in ((4, 16.84, 6), (3, 30.81, 7), (2, 44.78, 4), (1, 58.75, 5)):
        rect(X(83.6), Y(y1 - 8.9), 70, 108, "#2f7a45", "#1d4d2b", 3)
        for i, (s, k) in enumerate((("CANH", "can"), ("CANL", "can"), ("GND", "gnd"))):
            y = Y(y1 - 3.5 * i)
            add(f'<circle cx="{X(86.5):g}" cy="{y:g}" r="9" fill="#cfd3d6" stroke="#555"/>')
            path([(X(86.5) + 9, y), (BX + BW + 44, y)])
            tag(BX + BW + 44, y, str(i + 1), s, k, 100)
            text(X(82.3), y + 5, "HLG"[i], 13, "bold", "middle", "#fff")
        text(BX + BW + 44, Y(y1 - 7) - 20, f"CAN{ch}", 16, "bold")
        text(BX + BW + 94, Y(y1 - 7) - 20, f"MCAN{mcan}", 13, fill="#666")
        text(X(70.6), Y(y1 - 3.5) + 5, f"CAN{ch}", 16, "bold", "middle", "#fff", rotate=-90)
        rect(X(73), Y(y1 - 7.6), 48, 24, "#2b2b2b", rx=3)
        rect(X(73) + 18, Y(y1 - 7.6) + 6, 14, 12, "#c9a227", rx=1)
        text(X(75.4), Y(y1 - 3.4), "120R", 12, "bold", "middle", "#fff")

    # 범례
    x, y = 40, H - 54
    for k, s, w in (("pwr", "전원 (5V · 3V3)", 135), ("gnd", "GND", 65), ("adc", "GPIO + ADC", 112), ("io", "GPIO", 68), ("jtag", "JTAG", 68),
                    ("uart", "UART0", 78), ("can", "CAN-FD", 85), ("i2c", "I2C5", 60)):
        rect(x, y - 13, 16, 16, C[k], rx=3)
        text(x + 22, y, s, 13)
        x += w + 22
    add(f'<circle cx="48" cy="{y + 24}" r="4.5" fill="#fff" stroke="#3d1b5c"/>')
    text(62, y + 29, "1번 핀", 13, fill="#333")
    text(130, y + 29, "IO 는 3.3 V 전용이다. 확장 헤더의 5V 는 출력이자 입력이고 헤더 쪽에 보호 회로가 없다.", 13, fill="#333")
    save("pinout.svg")


# ------------------------------------------------------------------ 블록도
def arrow():
    add('<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
        '<path d="M0 0L10 5L0 10z" fill="#666"/></marker></defs>')


def box(x, y, w, h, t, sub="", col="#2f6fd6", bg="#f5f8fe", dash=False):
    add(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="8" fill="{bg}" stroke="{col}" stroke-width="1.8"' + (' stroke-dasharray="6 4"' if dash else "") + "/>")
    cy = y + h / 2
    text(x + w / 2, cy + (5 if not sub else -4), t, 15, "bold", "middle")
    if sub:
        text(x + w / 2, cy + 16, sub, 12.5, "normal", "middle", "#555")


def wire(pts, both=True):
    path(pts, "#666", 1.8, (' marker-start="url(#a)"' if both else "") + ' marker-end="url(#a)"')


def block():
    W, H = 1400, 1010
    begin(W, H, "BARAM-ECAT-H6E R1.0 블록도")
    arrow()
    text(40, 50, "BARAM-ECAT-H6E R1.0 — Block Diagram", 26, "bold")

    MX, MW, MY, MH = 520, 360, 180, 510
    rect(MX, MY, MW, MH, "#5b2a86", "#3d1b5c", 14, 2)
    text(MX + MW / 2, MY + 236, "HPM6E8YIGN1", 23, "bold", "middle", "#fff")
    text(MX + MW / 2, MY + 262, "RISC-V 듀얼 코어", 14, "normal", "middle", "#e6daf3")
    text(MX + MW / 2, MY + 282, "600 MHz", 14, "normal", "middle", "#e6daf3")
    text(MX + MW / 2, MY + 302, "내장 플래시 4 MB", 14, "normal", "middle", "#e6daf3")

    E, U, N, I, G = ("#7a4fc9", "#f8f5fd"), ("#2e9e5b", "#f3fbf6"), ("#c9741a", "#fef8f1"), ("#b03a86", "#fdf4fa"), ("#777", "#f7f7f7")
    left = [(("RJ45 P0 IN", "EtherCAT 입력"), None, "PHY0", E), (("RJ45 P1 OUT", "EtherCAT 출력"), None, "PHY1", E),
            (("USB-C · USB", "USB 2.0 High-Speed"), None, "USB0", U), (("USB-C · DBG", "PC 시리얼"), ("CH343P", "USB-UART"), "UART14", U),
            (("JTAG 10핀", "디버그 + UART"), None, "JTAG · UART0", U), (("크리스털", "24 MHz"), None, "XTAL", G)]
    right = [(("CAN1~4 나사 단자", "H · L · G"), ("TCAN1044V ×4", "TVS · 120 Ω 스위치"), "MCAN4~7", N),
             (("W25Q128JV", "저장용 플래시 16 MB"), None, "SPI7 (4선)", I), (("AT24C32", "ESC EEPROM"), None, "ESC I2C", E),
             (("QWIIC ×2", "3.3 V I2C"), None, "I2C5", I), (("ID · CFG 스위치", "4비트 ×2"), None, "GPIO", G),
             (("버튼 · LED", "USER · U0 · U1 · RUN · ERR"), None, "GPIO · ESC", G)]
    bh, step = 58, 82
    for k, (a, b, port, col) in enumerate(left):
        y = MY + 21 + k * step
        c = y + bh / 2
        if b:
            box(40, y, 180, bh, *a, *col)
            box(270, y, 170, bh, *b, *col)
            wire([(222, c), (268, c)])
            wire([(442, c), (MX - 2, c)])
        else:
            box(40, y, 180, bh, *a, *col)
            wire([(222, c), (MX - 2, c)], both=port != "XTAL")
        text(MX + 14, c + 5, port, 13, "bold", "start", "#fff")
    for k, (a, b, port, col) in enumerate(right):
        y = MY + 21 + k * step
        c = y + bh / 2
        box(1180, y, 180, bh, *a, *col)
        if b:
            box(960, y, 170, bh, *b, *col)
            wire([(1132, c), (1178, c)])
            wire([(MX + MW + 2, c), (958, c)])
        else:
            if port == "GPIO":
                wire([(1178, c), (MX + MW + 2, c)], False)
            else:
                wire([(MX + MW + 2, c), (1178, c)])
        text(MX + MW - 14, c + 5, port, 13, "bold", "end", "#fff")
    for y, y1, y2, s, d in ((86, 146, MY - 2, "EXT-R 2×20", "IO 34개 · PB, PC"), (724, MY + MH + 2, 722, "EXT-L 2×20", "IO 34개 · PE, PF (ADC)")):
        box(MX + 60, y, MW - 120, 58, s, d, "#0f8a8a", "#f1fafa")
        wire([(MX + MW / 2, y1), (MX + MW / 2, y2)])

    # 전원
    P = ("#d64545", "#fef5f5")
    rect(24, 810, W - 48, 176, "#fffdfd", "#e3b5b5", 10)
    text(40, 836, "전원", 16, "bold", fill=P[0])
    for k, s in enumerate(("USB-C · USB", "USB-C · DBG")):
        y = 846 + k * 68
        box(40, y, 150, 54, s, "5 V", *P)
        box(240, y, 130, 54, "PTC", "1.1 A", *P)
        box(420, y, 150, 54, "LM66100", "역전류 차단", *P)
        wire([(192, y + 27), (238, y + 27)], False)
        wire([(372, y + 27), (418, y + 27)], False)
    path([(570, 873), (596, 873), (596, 941), (570, 941)], "#666", 1.8)
    wire([(596, 907), (634, 907)], False)
    box(636, 880, 100, 54, "+5V", "", *P)
    wire([(738, 907), (798, 907)], False)
    box(800, 880, 140, 54, "TLV62569", "DC-DC", *P)
    wire([(942, 907), (1002, 907)], False)
    box(1004, 880, 100, 54, "+3V3", "", *P)
    wire([(1106, 907), (1166, 907)], False)
    box(1168, 880, 192, 54, "MCU · 주변 회로", "VDD_SOC 는 MCU 내장 DCDC", *P)
    text(686, 958, "CAN 트랜시버 · EXT 1번", 12.5, "normal", "middle", "#555")
    text(1054, 958, "EXT 2번 · QWIIC · JTAG", 12.5, "normal", "middle", "#555")
    save("block.svg")


# ------------------------------------------------------------------ SoM 핀맵
def som_pins():
    """{'J1': {핀번호: (MCU 핀, 신호 이름)}, 'J2': ...}. 원본은 tools/easyeda-som/conn.json(커넥터)과 기존 보드의 신호 표"""
    sys.path.insert(0, os.path.join(ROOT, "tools", "easyeda-som"))
    from nets_som import CONN, SIG
    ball = {net: pin for pin, net in SIG.items()}
    out = {j: {int(n): (ball.get(net, net.replace("+", "")), net) for n, net in CONN[j].items()} for j in ("J1", "J2")}
    assert all(sorted(v) == list(range(1, 81)) for v in out.values())
    return out


def som_pinout(ext):
    W, H, Y0, DY = 1480, 1170, 172, 23
    K = {**C, "eth": "#8a6d00", "sys": "#5f6b7a"}
    adc = {v[0] for side in ext.values() for v in side.values() if v[2] == "adc"}

    def kind(pin, net):
        if net == "+3V3":
            return "pwr"
        if net == "GND":
            return "gnd"
        if net.startswith(("PHY", "MD", "USB0")):
            return "eth"
        if net.startswith(("JTAG", "BOOT", "RSTN", "WKUP")):
            return "jtag"
        for head, k in (("CAN", "can"), ("QWIIC", "i2c"), ("UART", "uart"), ("DBG", "uart"), ("V5", "adc"), ("EXT", "adc" if pin in adc else "io")):
            if net.startswith(head):
                return k
        return "sys"

    def tag(x, y, num, label, k, w, left, net=""):
        """left: 커넥터 왼쪽 줄. 번호 칸은 커넥터 쪽, 신호 이름은 바깥쪽"""
        rect(x, y - 10, w, 20, K[k], rx=4)
        nx = x + w - 25 if left else x + 3
        rect(nx, y - 8, 22, 16, "#fff", rx=3)
        text(nx + 11, y + 4, num, 11, "bold", "middle", K[k])
        text(x + (w - 25) / 2 + (0 if left else 25), y + 4.5, label, 12, "bold", "middle", "#fff")
        if net:
            text(x - 7 if left else x + w + 7, y + 4.5, net, 12, "normal", "end" if left else "start", "#333")

    begin(W, H, "BARAM-H6E-SOM R1.0 커넥터 핀맵")
    text(40, 50, "BARAM-H6E-SOM R1.0 — Connector Pinout", 26, "bold")
    text(40, 78, "색 칸은 MCU 핀 이름, 바깥 글자는 회로도의 신호 이름 · J1, J2 는 부품 면에서 본 커넥터를 시계 방향으로 90도 돌린 모양", 15, fill="#555")

    def column(cx, ref, pins):
        tw, bw = 100, 46
        text(cx, Y0 - 48, ref, 22, "bold", "middle")
        text(cx, Y0 - 28, "DF40C-80DP-0.4V(51)", 12, "normal", "middle", "#555")
        rect(cx - bw / 2, Y0 - 16, bw, 39 * DY + 32, "#2b2b2b", rx=5)
        rect(cx - 7, Y0 - 6, 14, 39 * DY + 12, "#4a4a4a", rx=3)
        for i in range(40):
            y = Y0 + i * DY
            for n, left in ((1 + i, True), (80 - i, False)):
                pin, net = pins[n]
                px = cx - bw / 2 - 6 if left else cx + bw / 2 - 8
                rect(px, y - 4, 14, 8, "#d9b54a", "#7a5d10")
                tag(cx - bw / 2 - 10 - tw if left else cx + bw / 2 + 10, y, n, pin, kind(pin, net), tw, left,
                    "" if net.replace("+", "") == pin else net)

    pins = som_pins()
    column(272, "J1", pins["J1"])
    column(W - 272, "J2", pins["J2"])

    # 가운데: 보드 두 면. 좌표는 mm, 원점은 보드 중심, 위가 +y (tools/easyeda-som/pcb/layout.py 와 같다)
    S, CX = 9.4, W / 2
    PCB, EDGE = "#1f6b45", "#134a2f"

    def board(cy, bottom):
        X = lambda x: CX + (-x if bottom else x) * S
        Y = lambda y: cy - y * S

        def box(x, y, w, h, fill, stroke="none", rx=2, extra=""):
            add(f'<rect x="{X(x) - w * S / 2:g}" y="{Y(y) - h * S / 2:g}" width="{w * S:g}" height="{h * S:g}" rx="{rx}" fill="{fill}" stroke="{stroke}"{extra}/>')

        rect(CX - 17.5 * S, cy - 15 * S, 35 * S, 30 * S, PCB, EDGE, 2.4 * S, 2)
        for mx in (-15.1, 15.1):
            for my in (-12.6, 12.6):
                add(f'<circle cx="{X(mx):g}" cy="{Y(my):g}" r="{2 * S:g}" fill="#d9b54a"/><circle cx="{X(mx):g}" cy="{Y(my):g}" r="{1.1 * S:g}" fill="#fff"/>')
        for ref, jy in (("J1", 12.1), ("J2", -12.1)):
            if bottom:
                box(0.4, jy, 17.6, 3.7, "none", "#bfe0cd", 3, ' stroke-dasharray="5 4" stroke-width="1.4"')
            else:
                box(0.4, jy, 17.6, 3.7, "#c9a227", rx=3)
                box(0.4, jy, 17.2, 2.0, "#2b2b2b", rx=2)
            text(X(0.4), Y(jy) + 5, ref, 13, "bold", "middle", "#fff")
            for n, nx, ny in ((1, -7.4, -1), (40, 8.2, -1), (41, 8.2, 1), (80, -7.4, 1)):   # 커넥터 네 끝의 핀 번호
                out = -1 if nx < 0 else 1
                text(X(nx + out * 1.95), Y(jy + ny * 1.05) + 4, n, 10.5, "bold", "middle", "#fff")
        return X, Y, box

    cy1, cy2 = 330, 718
    text(CX, cy1 - 15 * S - 36, "부품 면", 16, "bold", "middle")
    text(CX, cy1 - 15 * S - 17, "꽂으면 캐리어를 향하는 면", 12.5, "normal", "middle", "#555")
    X, Y, box = board(cy1, False)
    for n, x, y, w, h, size in (("HPM6E8Y", 3.2, 0, 12, 12, 15), ("FLASH", -14.35, 4.35, 5.3, 5.3, 10.5), ("EEPROM", -14.35, -5.35, 5.2, 4.9, 10.5)):
        box(x, y, w, h, "#1d1d1d", rx=3)
        text(X(x), Y(y) + 5, n, size, "bold", "middle", "#eee")
    box(-2.85, -8.2, 3, 3, "#555")
    box(14.5, 0, 2.5, 3.2, "#c9ced6", "#8b929c")
    yb = cy1 + 15 * S + 16
    path([(CX - 17.5 * S, yb), (CX + 17.5 * S, yb)], "#777", 1.2)
    for x in (CX - 17.5 * S, CX + 17.5 * S):
        path([(x, yb - 5), (x, yb + 5)], "#777", 1.2)
    text(CX, yb + 17, "35 × 30 mm · M2 홀 간격 30.2 × 25.2 mm", 12.5, "normal", "middle", "#555")

    text(CX, cy2 - 15 * S - 36, "아랫면", 16, "bold", "middle")
    text(CX, cy2 - 15 * S - 17, "꽂았을 때 위에서 보이는 면 · 점선은 반대 면의 커넥터", 12.5, "normal", "middle", "#555")
    X, Y, box = board(cy2, True)
    add(f'<path d="M{CX - 12.65 * S:g} {cy2 - 14.55 * S:g}h{2.2 * S:g}l{-2.2 * S:g} {2.2 * S:g}z" fill="#fff"/>')
    text(CX, cy2 + 2, "BARAM-H6E-SOM", 17, "bold", "middle", "#fff")
    text(CX, cy2 + 22, "삼각형: 방향 표시", 11.5, "normal", "middle", "#cfe6d9")
    for i in range(5):
        for x in (-15.23, -16.5):
            hole = i == 0
            add(f'<circle cx="{X(x):g}" cy="{Y(2.94 - 1.27 * i):g}" r="{(0.5 if hole else 0.4) * S:g}" fill="#d9b54a"/>')
            if hole:
                add(f'<circle cx="{X(x):g}" cy="{Y(2.94):g}" r="{0.3 * S:g}" fill="#fff"/>')
    text(X(-15.87), Y(4.6), "J3", 12, "bold", "middle", "#fff")

    y3 = cy2 + 15 * S + 40
    text(CX, y3, "J3 · JTAG 패드", 16, "bold", "middle")
    text(CX, y3 + 19, "아랫면 1.27 mm 2×5 · 1, 2번은 도금 구멍 0.6 mm", 12.5, "normal", "middle", "#555")
    J = (("3V3", ""), ("PA04", "JTAG_TDO"), ("PA05", "JTAG_TDI"), ("PA06", "JTAG_TCK"), ("PA07", "JTAG_TMS"), ("PA08", "JTAG_TRST"),
         ("PA01", "DBG_RX"), ("PA00", "DBG_TX"), ("GND", ""), ("GND", ""))
    for n, (pin, net) in enumerate(J, 1):
        left, y = n % 2 == 1, y3 + 46 + (n - 1) // 2 * DY
        tag(CX - 18 - 74 if left else CX + 18, y, n, pin, kind(pin, net or {"3V3": "+3V3"}.get(pin, pin)), 74, left, net)
        add(f'<circle cx="{CX - 9 if left else CX + 9:g}" cy="{y:g}" r="6.5" fill="#d9b54a" stroke="#7a5d10"/>')
        if n < 3:
            add(f'<circle cx="{CX - 9 if left else CX + 9:g}" cy="{y:g}" r="3.4" fill="#fff" stroke="#7a5d10"/>')

    leg = (("pwr", "3.3 V 전원"), ("gnd", "GND"), ("eth", "이더넷 · USB"), ("io", "GPIO"), ("adc", "GPIO (ADC 가능)"), ("can", "CAN"),
           ("uart", "UART"), ("i2c", "I2C"), ("jtag", "JTAG · 리셋 · 부팅"), ("sys", "스위치 · LED 용 GPIO"))
    x = 88
    for k, t in leg:
        rect(x, H - 58, 16, 16, K[k], rx=3)
        text(x + 23, H - 45, t, 13.5)
        x += 23 + sum(12 if ord(c) > 0x3000 else 4 if c in " ·()" else 8.6 for c in t) + 30
    save("som-pinout.svg")


# ------------------------------------------------------------------ SoM 블록도
def som_block():
    W, H = 1400, 1090
    begin(W, H, "BARAM-H6E-SOM R1.0 블록도")
    arrow()
    text(40, 50, "BARAM-H6E-SOM R1.0 — Block Diagram", 26, "bold")
    text(40, 78, "점선 상자는 캐리어 보드에 두는 것 · 선 위의 숫자는 커넥터 핀 수 (J1, J2 에 GND 14핀과 3.3 V 3핀씩 더 있음)", 15, fill="#555")

    SX, SW, SY, SH = 290, 820, 104, 962
    rect(SX, SY, SW, SH, "#f3faf6", "#1f6b45", 16, 2.4)
    text(SX + 20, SY + 30, "BARAM-H6E-SOM", 16, "bold", fill="#1f6b45")
    text(SX + 20, SY + 49, "35 × 30 mm", 12.5, fill="#1f6b45")
    MX, MW, MY, MH = 500, 400, 246, 490
    rect(MX, MY, MW, MH, "#5b2a86", "#3d1b5c", 14, 2)
    text(MX + MW / 2, MY + 226, "HPM6E8YIGN1", 23, "bold", "middle", "#fff")
    for k, t in enumerate(("RISC-V 듀얼 코어", "600 MHz", "내장 플래시 4 MB")):
        text(MX + MW / 2, MY + 252 + k * 20, t, 14, "normal", "middle", "#e6daf3")

    E, U, N, I, G, A = ("#7a4fc9", "#f8f5fd"), ("#2e9e5b", "#f3fbf6"), ("#c9741a", "#fef8f1"), ("#b03a86", "#fdf4fa"), ("#777", "#f7f7f7"), ("#0f8a8a", "#f1fafa")
    # (이름, 설명, MCU 쪽 이름, 색, 양방향, 이 줄에 들어가는 신호)
    left = [("이더넷 P0", "트랜스포머 내장 RJ45", "PHY0", E, True, r"PHY0_[TR]D"), ("GPIO 34개", "PB, PC", "GPIO", A, True, r"EXT_R"),
            ("CAN2~4", "CAN 트랜시버", "MCAN4 · 6 · 7", N, True, r"CAN"), ("UART14", "시리얼", "UART14", U, True, r"UART14"),
            ("JTAG", "TDO · TDI · TCK · TMS", "JTAG", U, True, r"JTAG"), ("부팅 · 스위치 · 버튼", "BOOT 2 · ID, CFG 8 · USER 1", "BOOT · GPIO", G, False, r"BOOT|ID\d|CFG|BTN")]
    right = [("이더넷 P1", "RJ45 · PHY LED · MDIO", "PHY1", E, True, r"PHY|MD"), ("USB 2.0 High-Speed", "USB 커넥터", "USB0", U, True, r"USB0"),
             ("GPIO 34개", "PE, PF (ADC 24개)", "GPIO · ADC", A, True, r"EXT_L"), ("CAN1", "CAN 트랜시버 · CAN2 STB", "MCAN5", N, True, r"CAN"),
             ("I2C5 · UART0", "QWIIC · 디버그 UART", "I2C5 · UART0", I, True, r"QWIIC|DBG"), ("리셋 · LED · 기타", "WKUP · TRST · 5 V 감지", "RSTN · GPIO", G, True, r"RSTN|LED|WKUP|JTAG|V5")]
    pins, bh, step = som_pins(), 56, 78
    for ref, rows, bx, jx in (("J1", left, 30, SX + 14), ("J2", right, W - 230, SX + SW - 58)):
        rect(jx, MY, 44, MH, "#2b2b2b", rx=6)
        text(jx + 28, MY + MH / 2, f"{ref} · DF40C 80핀", 15, "bold", "middle", "#fff", rotate=-90)
        L, rest = ref == "J1", [net for _, net in pins[ref].values() if net not in ("GND", "+3V3")]
        for k, (t, sub, port, col, both, pat) in enumerate(rows):
            y = MY + 22 + k * step
            c = y + bh / 2
            n = len([v for v in rest if re.match(pat, v)])
            rest = [v for v in rest if not re.match(pat, v)]
            box(bx, y, 200, bh, t, sub, *col, dash=True)
            wire([(bx + 202, c), (jx - 2, c)] if L else [(bx - 2, c), (jx + 46, c)], both)
            wire([(jx + 46, c), (MX - 2, c)] if L else [(jx - 2, c), (MX + MW + 2, c)], both)
            text((bx + 202 + SX) / 2 if L else (bx - 2 + SX + SW) / 2, c - 8, n, 12.5, "bold", "middle", "#444")
            text(MX + 14 if L else MX + MW - 14, c + 5, port, 13, "bold", "start" if L else "end", "#fff")
        assert not rest, (ref, rest)

    for k, (t, sub, port, col) in enumerate((("W25Q128JV", "플래시 16 MB", "SPI7 (4선)", I), ("AT24C32", "ESC EEPROM", "ESC I2C", E), ("크리스털", "24 MHz", "XTAL", G))):
        x = MX + k * 138
        box(x, 144, 124, 56, t, sub, *col)
        wire([(x + 62, 202), (x + 62, MY - 2)], port != "XTAL")
        text(x + 62, MY + 20, port, 13, "bold", "middle", "#fff")
    text(MX + MW / 2, MY + MH - 12, "JTAG · UART0", 13, "bold", "middle", "#fff")
    wire([(MX + MW / 2, MY + MH + 2), (MX + MW / 2, 780)])
    box(MX + 80, 782, MW - 160, 56, "J3 · JTAG 패드", "아랫면 1.27 mm 2×5, 집게용", *U)

    # 전원
    P = ("#d64545", "#fef5f5")
    rect(SX + 14, 862, SW - 28, 188, "#fffdfd", "#e3b5b5", 10)
    text(SX + 30, 888, "전원", 16, "bold", fill=P[0])
    box(30, 930, 200, 56, "3.3 V 전원", "캐리어에서 공급", *P, dash=True)
    text((232 + SX) / 2, 950, "6", 12.5, "bold", "middle", "#444")
    wire([(232, 958), (SX + 36, 958)], False)
    box(SX + 38, 930, 130, 56, "+3V3", "J1 · J2 · J3", *P)
    x0, xm, x1, x2, xe = SX + 168, 492, 526, 776, SX + SW - 30
    path([(x0, 958), (xm, 958)], "#666", 1.8)
    path([(xm, 899), (xm, 1017)], "#666", 1.8)
    for y in (899, 958, 1017):
        wire([(xm, y), (x1 - 2, y)], False)
    box(x1, 876, xe - x1, 46, "MCU IO · 플래시 · EEPROM", "", *P)
    for y, a, b in ((958, ("페라이트 비드", "L1"), ("+3V3A", "MCU 아날로그 전원")), (1017, ("MCU 내장 DCDC", "인덕터 L2 4.7 µH"), ("VDD_SOC", "MCU 코어 전원"))):
        box(x1, y - 23, 190, 46, *a, *P)
        wire([(x1 + 192, y), (x2 - 2, y)], False)
        box(x2, y - 23, xe - x2, 46, *b, *P)
    save("som-block.svg")


# ------------------------------------------------------------------ MINI(캐리어) 핀맵
def mini_pins(ext):
    """{'R': [(핀 이름, 기능, 종류)] * 14, 'L': ...}. 원본은 회로도 소스 tools/easyeda-mini/pages/som.py, ADC 채널은 docs/changes.md"""
    src = open(os.path.join(ROOT, "tools", "easyeda-mini", "pages", "som.py"), encoding="utf-8").read()
    adc = {p: re.search(r"ADC[\d/]+_IN\d+", f) for side in ext.values() for p, f, _ in side.values()}
    out = {}
    for ref, body in re.findall(r"'(CN1[01])':\((.*?\))\)[,}]", src, re.S):
        rows = [("5V", "전원 출력", "pwr"), ("3V3", "전원 출력", "pwr"), ("GND", "", "gnd")]
        for _, pin, fn in re.findall(r"\('(\w+)','(\w+)','([^']*)'\)", body):
            pin = "P" + pin
            if "ADC" in fn:
                ch = adc[pin][0]
                n = re.search(r"IN(\d+)", fn)
                assert not n or int(n[1]) == int(ch.split("_IN")[1]), (pin, fn, ch)
                fn = " · ".join([v for v in fn.split(" / ") if not v.startswith("ADC")] + [ch.replace("_", " ")])
            kind = next((k for t, k in (("SPI", "spi"), ("UART", "uart"), ("I2C", "i2c"), ("ADC", "adc")) if fn.startswith(t)), "sys")
            rows.append((pin, fn, kind))
        out["R" if ref == "CN11" else "L"] = rows
    assert all(len(v) == 14 for v in out.values()) and len(out) == 2
    return out


def mini_pinout(ext):
    W, H, S = 1400, 1236, 11
    K = {**C, "spi": "#2f6fd6", "sys": "#5f6b7a"}
    BW, BH = 79.6 * S, 48.5 * S
    BX, BY = 262, 318
    X = lambda x: BX + (x + 39.8) * S          # 좌표는 mm, 원점은 보드 중심, 위가 +y (tools/easyeda-mini/pcb/layout.py 와 같다)
    Y = lambda y: BY + (24.25 - y) * S
    SX = -3.1                                  # SoM 과 확장 헤더의 중심

    def bx(x, y, w, h, fill, stroke="none", rx=3, extra=""):
        add(f'<rect x="{X(x) - w * S / 2:g}" y="{Y(y) - h * S / 2:g}" width="{w * S:g}" height="{h * S:g}" rx="{rx}" fill="{fill}" stroke="{stroke}"{extra}/>')

    def hole(x, y, pad, d):
        add(f'<circle cx="{X(x):g}" cy="{Y(y):g}" r="{pad * S / 2:g}" fill="#d9b54a"/><circle cx="{X(x):g}" cy="{Y(y):g}" r="{d * S / 2:g}" fill="#fff"/>')

    def vtag(x, y, num, label, kind, up, h=70, w=23):
        rect(x - w / 2, y, w, h, K[kind], rx=4)
        ny = y + h - 21 if up else y + 3
        rect(x - w / 2 + 2, ny, w - 4, 18, "#fff", rx=3)
        text(x, ny + 13, num, 11, "bold", "middle", K[kind])
        text(x + 4.5, y + (h - 21) / 2 + (0 if up else 21), label, 12.5, "bold", "middle", "#fff", rotate=-90)

    begin(W, H, "BARAM-H6E-MINI R1.0 커넥터 핀맵")
    text(40, 50, "BARAM-H6E-MINI R1.0 — Connector Pinout", 26, "bold")
    text(40, 78, "보드 윗면, 가로 화면 기준 · 색 칸은 MCU 핀 이름 (보드 바텀 실크는 P 를 뺀 이름: PF13 → F13) · EXT-R, EXT-L 의 탑 실크는 EX-R, EX-L", 15, fill="#555")
    rect(BX, BY, BW, BH, "#1f5fa8", "#143f72", 3 * S, 2)
    for x in (-36.8, 36.8):
        for y in (-21.25, 21.25):
            hole(x, y, 5.4, 3.2)

    # SoM 자리
    bx(SX, 0, 35, 30, "#1a5190", "#cfe0f5", 6, ' stroke-dasharray="7 5" stroke-width="1.6"')
    for x in (-15.1, 15.1):
        for y in (-12.6, 12.6):
            hole(SX + x, y, 4, 2.2)
    add(f'<path d="M{X(SX - 12.65):g} {Y(14.55):g}h{2.2 * S:g}l{-2.2 * S:g} {2.2 * S:g}z" fill="#fff"/>')
    for ref, y in (("J1", 12.1), ("J2", -12.1)):
        bx(-3.5, y, 18.4, 4, "#c9a227")
        bx(-3.5, y, 18.4, 2.6, "#1d1d1d", rx=2)
        text(X(-3.5), Y(y) + 4.5, f"{ref} · 80핀 소켓", 12, "bold", "middle", "#eee")
    text(X(SX), Y(0.6), "BARAM-H6E-SOM", 22, "bold", "middle", "#fff")
    text(X(SX), Y(0.6) + 24, "꽂는 자리 · 보드 간격 3.0 mm · M2 홀 4개", 13, "normal", "middle", "#cfe0f5")
    text(X(SX), Y(0.6) + 45, "흰 삼각형을 SoM 의 삼각형과 맞춘다", 13, "normal", "middle", "#cfe0f5")
    text(X(SX), Y(-18.3), "BARAM-H6E-MINI R1.0", 17, "bold", "middle", "#fff")

    # 확장 헤더: 1번이 왼쪽
    pins = mini_pins(ext)
    for side, y in (("R", 22.86), ("L", -22.86)):
        up = side == "R"
        bx(SX, y, 14 * 2.54, 2.54, "#1d1d1d", rx=2)
        for i, (name, fn, kind) in enumerate(pins[side]):
            x = X(SX - 16.51 + 2.54 * i)
            rect(x - 4.5, Y(y) - 4.5, 9, 9, "#d9b54a", "#7a5d10")
            path([(x, BY - 2), (x, BY - 18)] if up else [(x, BY + BH + 2), (x, BY + BH + 18)])
            vtag(x, BY - 88 if up else BY + BH + 18, i + 1, name, kind, up)
            if fn:
                text(x + 4.5, BY - 96 if up else BY + BH + 96, fn, 12.5, "normal", "start" if up else "end", "#333", rotate=-90)
        add(f'<circle cx="{X(SX - 18.7):g}" cy="{Y(y):g}" r="4.5" fill="#fff"/>')
        text(X(SX - 17.78), Y(20.3 if up else -20.3) + 5, f"EX-{side}", 14, "bold", "start", "#fff")
        text(X(SX - 18.9), BY - 60 if up else BY + BH + 48, f"EXT-{side}", 17, "bold", "end")
        text(X(SX - 18.9), BY - 40 if up else BY + BH + 68, "2.54 mm 1×14", 13, "normal", "end", "#555")

    # JTAG: 위쪽 변, 1번이 오른쪽
    bx(24.4, 21.6, 17, 4.6, "#8d8a80", "#555")
    for i, s in enumerate("3V3 TDO TDI TCK TMS TRST RX TX GND GND".split()):
        x, tx = X(30.025 - 1.25 * i), X(25.6 + 9 - 2 * i)
        kind = {"3V3": "pwr", "GND": "gnd", "RX": "uart", "TX": "uart"}.get(s, "jtag")
        rect(x - 3, Y(20.1), 6, 14, "#d9b54a", "#7a5d10")
        path([(x, BY - 2), (x, BY - 7), (tx, BY - 26), (tx, BY - 32)])
        vtag(tx, BY - 102, i + 1, s, kind, True, w=20)
    text(X(25.6), BY - 136, "JTAG · 1.25 mm 10핀", 16, "bold", "middle")
    text(X(25.6), BY - 116, "RX·TX 는 이 보드 기준 (UART0)", 12, "normal", "middle", "#666")
    text(X(24.4), Y(21.9), "JTAG", 13, "bold", "middle", "#fff")
    add(f'<circle cx="{X(31.4):g}" cy="{Y(18.4):g}" r="4" fill="#fff"/>')

    # 왼쪽 변: CAN, USB-C
    bx(-36.4, 8.6, 8, 11.6, "#2f7a45", "#1d4d2b")
    for i, (s, k, y) in enumerate((("CANH", "can", 12.1), ("CANL", "can", 8.6), ("GND", "gnd", 5.1))):
        add(f'<circle cx="{X(-36.2):g}" cy="{Y(y):g}" r="9" fill="#cfd3d6" stroke="#555"/>')
        path([(X(-36.2) - 9, Y(y)), (BX - 22, Y(y))])
        rect(BX - 118, Y(y) - 11, 96, 22, K[k], rx=4)
        rect(BX - 43, Y(y) - 9, 18, 18, "#fff", rx=3)
        text(BX - 34, Y(y) + 4, i + 1, 11, "bold", "middle", K[k])
        text(BX - 81, Y(y) + 4.5, s, 13, "bold", "middle", "#fff")
        text(X(-31.5), Y(y) + 5, "HLG"[i], 13, "bold", "middle", "#fff")
    text(BX - 22, Y(12.1) - 44, "CAN1", 16, "bold", "end")
    text(BX - 22, Y(12.1) - 24, "3.5 mm 나사 단자 · MCAN5", 13, "normal", "end", "#555")
    bx(-24.45, 8.6, 5, 4, "#1d1d1d")
    text(X(-24.45), Y(8.6) + 4, "CAN", 11, "bold", "middle", "#ccc")
    bx(-27.25, 15.2, 5.6, 3, "#2b2b2b")
    bx(-28.1, 15.2, 1.6, 1.2, "#c9a227", rx=1)
    text(X(-27.25), Y(17.4), "120R", 12, "bold", "middle", "#fff")
    bx(-36.4, -8.6, 8, 9, "#d5d7db", "#777", 9)
    text(X(-36.2), Y(-8.6) + 5, "USB", 14, "bold", "middle", "#333")
    text(BX - 22, Y(-8.6) - 14, "USB-C", 16, "bold", "end")
    for k, s in enumerate(("5V 입력 · USB0", "USB 2.0 High-Speed")):
        text(BX - 22, Y(-8.6) + 7 + k * 19, s, 13, "normal", "end", "#555")
    bx(-22.6, -17.4, 4, 4, "#777")
    bx(-27, -17.4, 2.8, 3, "#1d1d1d")
    text(X(-25), Y(-14.4), "3.3 V DC-DC", 11.5, "bold", "middle", "#fff")

    # 오른쪽 변: RJ45
    for cy, silk, t, d in ((9.1, "P0 IN", "RJ45 · P0 IN", "EtherCAT 입력 (PHY0)"), (-9.1, "P1 OUT", "RJ45 · P1 OUT", "EtherCAT 출력 (PHY1)")):
        bx(30.3, cy, 24.2, 16, "#b9bcc2", "#777", 5)
        text(X(30.3), Y(cy) + 6, silk, 18, "bold", "middle", "#333")
        text(BX + BW + 44, Y(cy) - 20, t, 16, "bold")
        for k, s in enumerate((d, "1 TD+ · 2 TD−", "3 RD+ · 6 RD−")):
            text(BX + BW + 44, Y(cy) + 2 + k * 19, s, 13, "normal", "start", "#555")

    # 버튼, LED
    for x, n in ((17.8, "RESET"), (23.4, "BOOT")):
        bx(x, -22, 4.2, 3.2, "#d8cfc0", "#999", 4)
        add(f'<circle cx="{X(x):g}" cy="{Y(-22):g}" r="10" fill="#bfb4a2"/>')
        text(X(x), Y(-19.5), n, 11.5, "bold", "middle", "#fff")
    for y, n, col in ((-19.2, "PWR", "#7fe07f"), (-21.1, "RUN", "#7fe07f"), (-23, "ERR", "#ff6b6b")):
        bx(28.1, y, 2, 1.1, col, rx=2)
        text(X(29.7), Y(y) + 4, n, 11.5, "bold", "start", "#fff")

    # 유저 버튼, 유저 LED: 핀 이름은 왼쪽 바깥에
    def ltag(y, pin, note):
        rect(BX - 118, y - 11, 96, 22, K["sys"], rx=4)
        text(BX - 70, y + 4.5, pin, 13, "bold", "middle", "#fff")
        text(BX - 126, y + 4.5, note, 13, "normal", "end", "#555")

    x, y = X(-27.23), Y(22.34)
    path([(x, y), (x, BY - 16), (BX - 22, BY - 16)])
    bx(-27.23, 22.34, 4.2, 3.2, "#d8cfc0", "#999", 4)
    add(f'<circle cx="{x:g}" cy="{y:g}" r="10" fill="#bfb4a2"/>')
    text(X(-30.4) + 4, y, "BTN", 11.5, "bold", "middle", "#fff", rotate=-90)
    text(BX - 22, BY - 36, "유저 버튼", 16, "bold", "end")
    ltag(BY - 16, "PA09", "누르면 LOW")
    text(BX - 22, Y(0.65) - 12, "유저 LED", 16, "bold", "end")
    for y, ty, n, pin in ((0.65, Y(0.65) + 7, "U0", "PD30"), (-1.25, Y(-1.25) + 12, "U1", "PD31")):
        path([(X(-27.5), Y(y)), (X(-37.5), Y(y)), (BX - 6, ty), (BX - 22, ty)])
        bx(-26.55, y, 2, 1.1, "#7fe07f", rx=2)
        text(X(-24.9), Y(y) + 4, n, 11.5, "bold", "start", "#fff")
        ltag(ty, pin, "HIGH 켜짐")

    # 범례
    x, y = 40, H - 76
    for k, s in (("pwr", "전원"), ("gnd", "GND"), ("spi", "SPI"), ("uart", "UART"), ("i2c", "I2C5 (4.7k 풀업 있음)"), ("adc", "ADC"), ("sys", "GPIO · PWM"), ("jtag", "JTAG"), ("can", "CAN-FD")):
        rect(x, y - 13, 16, 16, K[k], rx=3)
        text(x + 22, y, s, 13)
        x += 22 + sum(13 if ord(c) > 0x3000 else 4 if c in " ·()" else 8.6 for c in s) + 28
    add(f'<circle cx="48" cy="{y + 24}" r="4.5" fill="#fff" stroke="#143f72"/>')
    text(62, y + 29, "1번 핀", 13, fill="#333")
    text(130, y + 29, "IO 는 3.3 V 전용이다. 확장 헤더의 5V 는 출력으로만 쓴다(역전류 차단 회로가 없다). 모든 신호 핀은 GPIO 로도 쓸 수 있다.", 13, fill="#333")
    save("mini-pinout.svg")


# ------------------------------------------------------------------ MINI(캐리어) 블록도
def mini_block():
    W, H = 1400, 880
    begin(W, H, "BARAM-H6E-MINI R1.0 블록도")
    arrow()
    text(40, 50, "BARAM-H6E-MINI R1.0 — Block Diagram", 26, "bold")
    text(40, 78, "가운데 짙은 초록 상자는 꽂아 쓰는 SoM 이고, 나머지가 이 보드에 있는 것이다", 15, fill="#555")
    MX, MW, MY, MH = 520, 360, 202, 348
    rect(MX, MY, MW, MH, "#1f6b45", "#134a2f", 14, 2)
    text(MX + MW / 2, MY + 140, "BARAM-H6E-SOM", 22, "bold", "middle", "#fff")
    for k, t in enumerate(("HPM6E8Y · 플래시 · EEPROM", "80핀 소켓 J1, J2")):
        text(MX + MW / 2, MY + 168 + k * 21, t, 13.5, "normal", "middle", "#d5ebdf")
    E, U, N, G, A = ("#7a4fc9", "#f8f5fd"), ("#2e9e5b", "#f3fbf6"), ("#c9741a", "#fef8f1"), ("#777", "#f7f7f7"), ("#0f8a8a", "#f1fafa")
    bh, step = 58, 82
    left = [(("CAN1 나사 단자", "H · L · G"), ("TCAN1044V", "TVS · 120 Ω 스위치"), "MCAN5", N, True), (("USB-C", "USB 2.0 High-Speed"), ("USBLC6-2", "ESD 보호"), "USB0", U, True),
            (("JTAG 10핀", "디버그 + UART"), None, "JTAG · UART0", U, True), (("버튼", "RESET · BOOT · BTN"), None, "RSTN · BOOT · PA09", G, False)]
    right = [(("RJ45 P0 IN", "EtherCAT 입력"), "PHY0", E, True), (("RJ45 P1 OUT", "EtherCAT 출력"), "PHY1", E, True), (("LED", "RUN · ERR · U0 · U1"), "ESC · PD30 · PD31", G, False)]
    for k, (a, b, port, col, both) in enumerate(left):
        y = MY + 22 + k * step
        c = y + bh / 2
        box(40, y, 180, bh, *a, *col)
        if b:
            box(270, y, 170, bh, *b, *col)
            wire([(222, c), (268, c)])
            wire([(442, c), (MX - 2, c)])
        else:
            wire([(222, c), (MX - 2, c)], both)
        text(MX + 14, c + 5, port, 13, "bold", "start", "#fff")
    for k, (a, port, col, both) in enumerate(right):
        y = MY + 22 + k * step + step / 2
        c = y + bh / 2
        box(1160, y, 200, bh, *a, *col)
        wire([(MX + MW + 2, c), (1158, c)], both)
        text(MX + MW - 14, c + 5, port, 13, "bold", "end", "#fff")
    for y, y1, y2, s, d in ((104, 164, MY - 2, "EXT-R 1×14", "SPI1(LCD) · UART14 · PWM"), (590, MY + MH + 2, 588, "EXT-L 1×14", "SPI5 · UART8 · I2C5 · ADC")):
        box(MX + 50, y, MW - 100, 58, s, d, *A)
        wire([(MX + MW / 2, y1), (MX + MW / 2, y2)])

    P = ("#d64545", "#fef5f5")
    rect(24, 676, W - 48, 180, "#fffdfd", "#e3b5b5", 10)
    text(40, 703, "전원", 16, "bold", fill=P[0])
    c = 761
    row = ((40, 150, "USB-C", "5 V"), (252, 150, "PTC", "1.1 A"), (464, 130, "+5V", ""), (656, 170, "TLV62569", "DC-DC"), (888, 130, "+3V3", ""), (1080, 280, "SoM · 주변 회로", "코어 전원은 SoM 안에서 만든다"))
    for k, (x, w, a, b) in enumerate(row):
        box(x, c - 28, w, 56, a, b, *P)
        if k:
            wire([(row[k - 1][0] + row[k - 1][1] + 2, c), (x - 2, c)], False)
    text(529, 813, "CAN 트랜시버 · EXT 1번(출력만)", 12.5, "normal", "middle", "#555")
    text(953, 813, "EXT 2번 · JTAG · PWR LED", 12.5, "normal", "middle", "#555")
    text(40, 842, "+5V 에 역전류 차단이 없으므로 USB 를 꽂은 채 확장 헤더로 5 V 를 넣지 않는다.", 13, fill="#333")
    save("mini-block.svg")


def tables(ext):
    """README 의 <!-- EXT-x --> 와 <!-- /EXT-x --> 사이를 헤더 핀 줄 모양 그대로의 표로 바꾼다."""
    f = os.path.join(ROOT, "README.md")
    if not os.path.exists(f):
        return
    s = open(f, encoding="utf-8").read()
    for side in "LR":
        cell = lambda n: ext[side][str(n)]
        fn = lambda n: cell(n)[1]
        t = ["| 기능 | 이름 | 핀 | 핀 | 이름 | 기능 |", "|---:|---:|:---:|:---:|:---|:---|"]
        t += [f"| {fn(n)} | **{cell(n)[0]}** | {n} | {n + 1} | **{cell(n + 1)[0]}** | {fn(n + 1)} |" for n in range(1, 41, 2)]
        a, b = f"<!-- EXT-{side} -->", f"<!-- /EXT-{side} -->"
        assert a in s and b in s, a
        s = s[:s.index(a) + len(a)] + "\n\n" + "\n".join(t) + "\n\n" + s[s.index(b):]
    open(f, "w", encoding="utf-8").write(s)
    print("ok README.md 표")


if __name__ == "__main__":
    e = ext_pins()
    pinout(e)
    block()
    som_pinout(e)
    som_block()
    mini_pinout(e)
    mini_block()
    tables(e)
