"""Breadboard wiring diagram for the servo laser turret -> breadboard-wiring.svg"""

W, H = 1320, 1000
o = []
A = o.append
RED, BLK, BRN, ORG, WHT, BLU = "#d62728", "#222222", "#7a4a22", "#f28c28", "#9a9a9a", "#1f5fbf"
L33 = "#e377c2"   # switched/keyed 3.3 V for the laser


def wire(pts, col, w=5, dash=None):
    d = "M " + " L ".join(f"{x},{y}" for x, y in pts)
    extra = f' stroke-dasharray="{dash}"' if dash else ""
    if not dash:
        A(f'<path d="{d}" fill="none" stroke="#fff" stroke-width="{w+5}" stroke-linecap="butt" stroke-linejoin="round"/>')
    A(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{extra}/>')


def dot(x, y, col="#111"):
    A(f'<circle cx="{x}" cy="{y}" r="5.5" fill="{col}" stroke="#fff" stroke-width="1.5"/>')


def text(x, y, t, size=14, col="#222", anchor="start", weight="400"):
    A(f'<text x="{x}" y="{y}" font-size="{size}" fill="{col}" text-anchor="{anchor}" font-weight="{weight}">{t}</text>')


def box(x, y, w, h, fill, title, sub=None, tcol="#fff", rx=8):
    A(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="#111" stroke-width="1.5"/>')
    if sub:
        text(x + w / 2, y + h / 2 - 3, title, 15, tcol, "middle", "700")
        text(x + w / 2, y + h / 2 + 15, sub, 12, tcol, "middle")
    else:
        text(x + w / 2, y + h / 2 + 5, title, 15, tcol, "middle", "700")


def pin(x, y, name, below=True):
    A(f'<rect x="{x-6}" y="{y-6}" width="12" height="12" fill="#e8c35a" stroke="#111"/>')
    text(x, y + (22 if below else -12), name, 12, "#fff", "middle", "700")


A(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, sans-serif">')
A(f'<rect width="{W}" height="{H}" fill="#ffffff"/>')
text(40, 42, "Laser turret: breadboard wiring (webcam on the turret)", 26, "#222", weight="700")
text(40, 68, "All GNDs are joined. The Nano and the webcam plug into the laptop by USB; servos and laser run on the 5 V wall supply.", 15, "#555")

# ---- breadboard ---------------------------------------------------------------
BX, BY, BW, BH = 60, 250, 1000, 420
A(f'<rect x="{BX}" y="{BY}" width="{BW}" height="{BH}" rx="14" fill="#f4f0e6" stroke="#cfc6b3" stroke-width="2"/>')
TP, TG = BY + 24, BY + 50          # top rails
BP, BG = BY + BH - 50, BY + BH - 24  # bottom rails
for y, col in ((TP, RED), (TG, BLU), (BP, L33), (BG, BLU)):
    A(f'<line x1="{BX+18}" y1="{y}" x2="{BX+BW-18}" y2="{y}" stroke="{col}" stroke-width="3" opacity="0.8"/>')
    for i in range(47):
        A(f'<rect x="{BX+38+i*20}" y="{y-2.5}" width="5" height="5" fill="#b9b09c"/>')
text(BX + BW + 12, TP + 5, "+5 V rail", 14, RED, weight="700")
text(BX + BW + 12, TG + 5, "GND rail", 14, BLU, weight="700")
text(BX + BW + 12, BP + 5, "+3.3 V laser rail", 14, "#b0508f", weight="700")
text(BX + BW + 12, BG + 5, "GND rail", 14, BLU, weight="700")
for r in range(5):
    for c in range(47):
        A(f'<rect x="{BX+38+c*20}" y="{BY+92+r*22}" width="5" height="5" fill="#dcd4c2"/>')
        A(f'<rect x="{BX+38+c*20}" y="{BY+250+r*22}" width="5" height="5" fill="#dcd4c2"/>')
A(f'<rect x="{BX+18}" y="{BY+205}" width="{BW-36}" height="30" fill="#e8e1d1"/>')
# join the two GND rails at the left end
wire([(BX + 30, TG), (BX + 30, BG)], BLK, 4)
dot(BX + 30, TG); dot(BX + 30, BG)
text(BX + 100, (TG + BG) / 2 - 40, "jumper wire:", 12, "#444")
text(BX + 100, (TG + BG) / 2 - 25, "top GND to bottom GND", 12, "#444")

# ---- wall supply, barrel jack, capacitor --------------------------------------
box(70, 95, 190, 52, "#555", "5 V 4 A wall supply", "Adafruit #1466")
wire([(165, 147), (165, 178)], "#555", 8)
box(110, 178, 110, 46, "#333", "Barrel jack", "#373")
wire([(135, 224), (135, TP)], RED); dot(135, TP)
wire([(195, 224), (195, TG)], BLK); dot(195, TG)
text(124, 240, "+", 15, RED, "middle", "700")
text(207, 240, "-", 15, "#222", "middle", "700")
CX = 300
A(f'<rect x="{CX-17}" y="{TP-70}" width="34" height="48" rx="7" fill="#1f3d7a" stroke="#111"/>')
A(f'<rect x="{CX+5}" y="{TP-70}" width="10" height="48" fill="#c9d3e6"/>')
wire([(CX - 8, TP - 22), (CX - 8, TP)], "#888", 3); dot(CX - 8, TP, RED)
wire([(CX + 10, TP - 22), (CX + 10, TG)], "#888", 3); dot(CX + 10, TG, BLU)
text(CX, TP - 80, "4700 µF capacitor", 13, "#222", "middle", "700")
text(CX + 24, TP - 56, "stripe (-) to GND", 12, "#555")

# ---- Nano straddling the centre channel ----------------------------------------
NX, NY, NW, NH = 640, BY + 112, 300, 210
box(NX, NY, NW, NH, "#0f6e7a", "Arduino Nano 33 BLE Sense Rev2", "3.3 V logic - never put 5 V on a pin")
PIN = {"D7": NX + 50, "D9": NX + 110, "D10": NX + 160, "GND": NX + 250}
for n, x in PIN.items():
    pin(x, NY, n)
A(f'<rect x="{NX+NW}" y="{NY+85}" width="30" height="40" fill="#aaa" stroke="#111"/>')
wire([(NX + NW + 30, NY + 105), (1110, NY + 105)], "#555", 8)
box(1110, NY + 78, 170, 54, "#555", "Laptop", "runs the tracking app")
box(1110, 95, 170, 56, "#3a3f47", "Webcam", "NexiGo, on the turret")
wire([(1195, 151), (1195, NY + 78)], "#555", 8)
text(1205, 205, "USB", 12, "#444")
text(1205, 221, "(USB-C adapter", 12, "#444")
text(1205, 237, "if needed)", 12, "#444")
text(NX + NW + 36, NY + 98, "Micro-USB", 12, "#444")
wire([(PIN["GND"], NY), (PIN["GND"], TG)], BLK); dot(PIN["GND"], TG)

# ---- servos (above the board) ----------------------------------------------------
def servo(x, name, sig_x, lane):
    box(x, 95, 160, 56, BLU, name, "MG90S, 180°")
    wire([(x + 30, 151), (x + 30, TG)], BRN); dot(x + 30, TG)
    wire([(x + 70, 151), (x + 70, TP)], RED); dot(x + 70, TP)
    wire([(x + 120, 151), (x + 120, lane), (sig_x, lane), (sig_x, NY)], ORG)
    text(x + 30, 172, "brown", 11, BRN, "middle"); text(x + 70, 172, "red", 11, RED, "middle")
    text(x + 120, 172, "orange", 11, ORG, "middle")

servo(400, "Pan servo", PIN["D9"], BY + 80)
servo(820, "Tilt servo", PIN["D10"], BY + 96)
A(f'<rect x="{BX+18}" y="{BY+66}" width="0" height="0"/>')

# ---- 10k pull-down: D7 to GND ------------------------------------------------------
RX = 560
wire([(PIN["D7"], NY), (PIN["D7"], NY - 22), (RX, NY - 22), (RX, BY + 190)], WHT, 4)
A(f'<rect x="{RX-10}" y="{BY+190}" width="20" height="60" rx="5" fill="#e6c9a0" stroke="#111"/>')
for i, c in enumerate(("#8b4513", "#000", "#f28c28")):
    A(f'<rect x="{RX-10}" y="{BY+198+i*10}" width="20" height="5" fill="{c}"/>')
wire([(RX, BY + 172), (RX, BY + 190)], "#888", 3)
wire([(RX, BY + 250), (RX, BG)], "#888", 3); dot(RX, BG)
text(RX - 18, BY + 225, "10 kΩ", 13, "#222", "end", "700")
text(RX - 18, BY + 241, "D7 to GND", 12, "#555", "end")
dot(RX, BY + 172, "#666")

# ---- MPM3610 3.3 V converter -------------------------------------------------------
MX, MY = 230, BY + 250
A(f'<rect x="{MX}" y="{MY-14}" width="150" height="70" rx="8" fill="#2b2b2b" stroke="#111" stroke-width="1.5"/>')
text(MX + 75, MY + 4, "3.3 V converter", 15, "#fff", "middle", "700")
text(MX + 75, MY + 20, "MPM3610 #4683", 12, "#fff", "middle")
for n, dx in (("VIN", 25), ("GND", 75), ("VOUT", 125)):
    pin(MX + dx, MY + 56, n, below=False)
wire([(MX + 25, MY + 56), (MX + 25, MY + 80), (BX + 90, MY + 80), (BX + 90, TP)], RED); dot(BX + 90, TP)
wire([(MX + 75, MY + 56), (MX + 75, BG)], BLK); dot(MX + 75, BG)
wire([(MX + 125, MY + 56), (MX + 125, 735)], L33)

# ---- below the board: key switch, MOSFET board, laser, buzzer ----------------------
KX, KY = 300, 735
A(f'<circle cx="{KX+70}" cy="{KY+42}" r="38" fill="#444" stroke="#111" stroke-width="1.5"/>')
A(f'<rect x="{KX+62}" y="{KY+22}" width="16" height="40" rx="3" fill="#ddd"/>')
text(KX + 70, KY + 104, "Key switch #5926", 14, "#222", "middle", "700")
text(KX + 70, KY + 121, "laser power only flows", 12, "#555", "middle")
text(KX + 70, KY + 136, "when the key is ON", 12, "#555", "middle")
wire([(MX + 125, 735), (MX + 125, KY + 42), (KX + 32, KY + 42)], L33); dot(KX + 32, KY + 42, L33)
wire([(KX + 108, KY + 42), (500, KY + 42), (500, BP)], L33); dot(500, BP, L33)

FX, FY = 640, 760
box(FX, FY, 170, 80, "#1e1e1e", "Laser switch board", "MOSFET driver #5648")
text(FX - 10, FY + 20, "JST cable #3893", 12, "#444", "end")
text(FX - 10, FY + 36, "plugs into this board", 12, "#444", "end")
for n, dx, col, src in (("V+ (red)", 30, RED, (680, BP)), ("GND (black)", 85, BLK, (735, BG)), ("In (white)", 140, WHT, None)):
    A(f'<rect x="{FX+dx-6}" y="{FY-8}" width="12" height="10" fill="#f5f5f5" stroke="#111"/>')
    text(FX + dx, FY + 98, n, 11, "#444", "middle")
wire([(FX + 30, FY - 8), (FX + 30, BP)], L33); dot(FX + 30, BP, L33)
wire([(FX + 85, FY - 8), (FX + 85, BG)], BLK); dot(FX + 85, BG)
wire([(FX + 140, FY - 8), (FX + 140, 712), (590, 712), (590, BY + 172), (RX, BY + 172)], WHT, 4)
text(FX + 150, 706, "In = D7 signal", 12, "#444")
# output terminals
A(f'<rect x="{FX+170}" y="{FY+14}" width="22" height="52" fill="#2a7d3a" stroke="#111"/>')
text(FX + 206, FY + 32, "+", 16, RED, "middle", "700")
text(FX + 206, FY + 60, "-", 18, "#222", "middle", "700")
# laser
LX, LY = 930, 760
A(f'<rect x="{LX}" y="{LY+18}" width="150" height="30" rx="6" fill="#c9a227" stroke="#111"/>')
A(f'<polygon points="{LX+150},{LY+22} {LX+180},{LY+33} {LX+150},{LY+44}" fill="#c9a227" stroke="#111"/>')
wire([(LX + 180, LY + 33), (LX + 290, LY + 33)], RED, 3, "8,6")
text(LX + 75, LY + 8, "250 mW laser (12 x 45 mm)", 14, "#222", "middle", "700")
wire([(FX + 192, FY + 26), (LX, LY + 26)], RED, 4)
wire([(FX + 192, FY + 56), (900, FY + 56), (900, LY + 40), (LX, LY + 40)], BLK, 4)
# buzzer in parallel with the laser
ZX, ZY = 930, 870
A(f'<circle cx="{ZX+30}" cy="{ZY+30}" r="28" fill="#222" stroke="#111"/>')
A(f'<circle cx="{ZX+30}" cy="{ZY+30}" r="6" fill="#555"/>')
text(ZX + 72, ZY + 26, "Buzzer (yours)", 14, "#222", weight="700")
text(ZX + 72, ZY + 44, "beeps whenever the laser is on", 12, "#555")
wire([(870, FY + 26), (870, ZY + 18), (ZX + 4, ZY + 18)], RED, 3)
wire([(885, FY + 56), (885, ZY + 42), (ZX + 4, ZY + 42)], BLK, 3)
dot(870, FY + 26, RED); dot(885, FY + 56)

# ---- legend --------------------------------------------------------------------------
lx, ly = 40, 920
items = [(RED, "+5 V"), (L33, "+3.3 V laser power"), (BLK, "GND"), (BRN, "servo GND (brown)"), (ORG, "servo signal"), (WHT, "laser on/off signal (D7)")]
for i, (c, t) in enumerate(items):
    x = lx + (i % 3) * 270
    y = ly + (i // 3) * 26
    wire([(x, y), (x + 36, y)], c, 5)
    text(x + 46, y + 5, t, 14, "#333")
A("</svg>")

open("breadboard-wiring.svg", "w").write("\n".join(o))
print("wrote breadboard-wiring.svg")
