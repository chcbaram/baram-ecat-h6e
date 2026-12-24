"""BARAM-ECAT-H6E README 그림 생성기.

    python3 docs/images/gen_images.py

pinout.svg(커넥터 핀맵), block.svg(블록도) 를 만들고 README.md 의 확장 헤더 표를 갱신한다.
확장 헤더 핀은 docs/changes.md 의 표를 그대로 읽는다. 커넥터 위치는 PCB 좌표(mm, 가로 화면)다.
"""
import os
import re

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
def block():
    W, H = 1400, 1010
    begin(W, H, "BARAM-ECAT-H6E R1.0 블록도")
    add('<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
        '<path d="M0 0L10 5L0 10z" fill="#666"/></marker></defs>')
    text(40, 50, "BARAM-ECAT-H6E R1.0 — Block Diagram", 26, "bold")

    def box(x, y, w, h, t, sub="", col="#2f6fd6", bg="#f5f8fe"):
        rect(x, y, w, h, bg, col, 8, 1.8)
        cy = y + h / 2
        text(x + w / 2, cy + (5 if not sub else -4), t, 15, "bold", "middle")
        if sub:
            text(x + w / 2, cy + 16, sub, 12.5, "normal", "middle", "#555")

    def wire(pts, both=True):
        path(pts, "#666", 1.8, (' marker-start="url(#a)"' if both else "") + ' marker-end="url(#a)"')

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
    tables(e)
