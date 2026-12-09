#!/usr/bin/env python3
"""AgentQuest Passport Pictures — Badge / Streak / Growth Idea (entry 2).

Concept: "Mission Boarding Pass" — a clean, light boarding-pass card on a dark
tarmac background, like the passport being scanned at the gate.
  * left stub: AGENTQUEST header, holder albuquer.ai, badge id AGENT-ID #1743
    huge and legible, streak counter DAY 1 / 7, day-1 punch hole, barcode
  * perforated divider (dotted cut line) between stub and body
  * right body: BOARDING PASS label, 7 streak punch slots (day 1 stamped,
    6 dotted), gold agent seal, growth-idea sentence in high-contrast ink
  * growth idea (one sentence, concrete, startable this week):
      "Ship weekly guild quests: five holders co-check-in for seven days to
       mint one shared crew badge on the existing mint flow, staged this week."
Pure Python, no dependencies: renders a pixel buffer, writes PNG.
"""

OUT_NAME = "entry.png"
W = H = 1024

# ---------------------------------------------------------------- palette
INK = (24, 28, 38)          # near-black navy text
TARMAC = (16, 20, 28)       # dark backdrop
CARD = (246, 243, 235)      # warm paper
CARD_SHADE = (232, 227, 215)
ACCENT = (198, 46, 60)      # boarding-pass red
GOLD = (176, 141, 62)
STAMP_BLUE = (40, 70, 130)

def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

# ---------------------------------------------------------------- canvas
px = [[TARMAC] * W for _ in range(H)]

def rect(x0, y0, x1, y1, color):
    for y in range(max(0, y0), min(H, y1)):
        row = px[y]
        for x in range(max(0, x0), min(W, x1)):
            row[x] = color

def fill_round_card(x0, y0, x1, y1, r, color):
    for y in range(max(0, y0), min(H, y1)):
        row = px[y]
        for x in range(max(0, x0), min(W, x1)):
            dx = 0 if x0 + r <= x <= x1 - r else min(abs(x - (x0 + r)), abs(x - (x1 - r)))
            dy = 0 if y0 + r <= y <= y1 - r else min(abs(y - (y0 + r)), abs(y - (y1 - r)))
            if dx * dx + dy * dy <= r * r:
                row[x] = color

def disc(cx, cy, rad, color):
    for y in range(int(cy - rad), int(cy + rad) + 1):
        for x in range(int(cx - rad), int(cx + rad) + 1):
            if 0 <= x < W and 0 <= y < H and (x - cx) ** 2 + (y - cy) ** 2 <= rad * rad:
                px[y][x] = color

def ring(cx, cy, rad, thick, color):
    r2, ro = rad * rad, (rad + thick) * (rad + thick)
    for y in range(int(cy - rad - thick), int(cy + rad + thick) + 1):
        for x in range(int(cx - rad - thick), int(cx + rad + thick) + 1):
            if 0 <= x < W and 0 <= y < H:
                d = (x - cx) ** 2 + (y - cy) ** 2
                if r2 <= d <= ro:
                    px[y][x] = color

# ---------------------------------------------------------------- 5x7 font
F = {
'A':["01110","10001","10001","11111","10001","10001","10001"],
'B':["11110","10001","10001","11110","10001","10001","11110"],
'C':["01111","10000","10000","10000","10000","10000","01111"],
'D':["11110","10001","10001","10001","10001","10001","11110"],
'E':["11111","10000","10000","11110","10000","10000","11111"],
'F':["11111","10000","10000","11110","10000","10000","10000"],
'G':["01111","10000","10000","10111","10001","10001","01110"],
'H':["10001","10001","10001","11111","10001","10001","10001"],
'I':["11111","00100","00100","00100","00100","00100","11111"],
'J':["00111","00010","00010","00010","00010","10010","01100"],
'K':["10001","10010","10100","11000","10100","10010","10001"],
'L':["10000","10000","10000","10000","10000","10000","11111"],
'M':["10001","11011","10101","10101","10001","10001","10001"],
'N':["10001","11001","10101","10011","10001","10001","10001"],
'O':["01110","10001","10001","10001","10001","10001","01110"],
'P':["11110","10001","10001","11110","10000","10000","10000"],
'Q':["01110","10001","10001","10001","10101","10010","01101"],
'R':["11110","10001","10001","11110","10100","10010","10001"],
'S':["01111","10000","10000","01110","00001","00001","11110"],
'T':["11111","00100","00100","00100","00100","00100","00100"],
'U':["10001","10001","10001","10001","10001","10001","01110"],
'V':["10001","10001","10001","10001","10001","01010","00100"],
'W':["10001","10001","10001","10101","10101","11011","10001"],
'X':["10001","10001","01010","00100","01010","10001","10001"],
'Y':["10001","10001","01010","00100","00100","00100","00100"],
'Z':["11111","00001","00010","00100","01000","10000","11111"],
'0':["01110","10001","10011","10101","11001","10001","01110"],
'1':["00100","01100","00100","00100","00100","00100","01110"],
'2':["01110","10001","00001","00110","01000","10000","11111"],
'3':["11110","00001","00001","01110","00001","00001","11110"],
'4':["00010","00110","01010","10010","11111","00010","00010"],
'5':["11111","10000","11110","00001","00001","10001","01110"],
'6':["01110","10000","11110","10001","10001","10001","01110"],
'7':["11111","00001","00010","00100","01000","01000","01000"],
'8':["01110","10001","10001","01110","10001","10001","01110"],
'9':["01110","10001","10001","01111","00001","00001","01110"],
' ':["00000","00000","00000","00000","00000","00000","00000"],
'.':["00000","00000","00000","00000","00000","00100","00100"],
',':["00000","00000","00000","00000","00110","00100","01000"],
'-':["00000","00000","00000","11111","00000","00000","00000"],
':':["00000","00100","00100","00000","00100","00100","00000"],
'/':["00001","00010","00010","00100","01000","01000","10000"],
'!':["00100","00100","00100","00100","00100","00000","00100"],
'?':["01110","10001","00001","00110","00100","00000","00100"],
"'":["00100","00100","00000","00000","00000","00000","00000"],
'#':["01010","11111","01010","01010","01010","11111","01010"],
'(':["00010","00100","01000","01000","01000","00100","00010"],
')':["01000","00100","00010","00010","00010","00100","01000"],
'+':["00000","00100","00100","11111","00100","00100","00000"],
'"':["01010","01010","00000","00000","00000","00000","00000"],
'%':["10001","00010","00100","00100","01000","10001","00000"],
}

def draw_text(x, y, text, color, scale=2, spacing=1):
    cx = x
    for ch in text.upper():
        g = F.get(ch, F['?'])
        for gy in range(7):
            for gx in range(5):
                if g[gy][gx] == '1':
                    rect(cx + gx * scale, y + gy * scale,
                         cx + gx * scale + scale, y + gy * scale + scale, color)
        cx += (5 + spacing) * scale
    return cx - x

def text_w(text, scale=2, spacing=1):
    return len(text) * (5 + spacing) * scale

def draw_text_wrapped(x, y, text, color, scale=2, max_w=440, leading=5):
    words, lines, cur = text.split(), [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if text_w(t, scale) <= max_w:
            cur = t
        else:
            lines.append(cur); cur = wd
    if cur:
        lines.append(cur)
    cy = y
    for ln in lines:
        draw_text(x, cy, ln, color, scale)
        cy += 7 * scale + leading
    return cy

# ---------------------------------------------------------------- backdrop
for y in range(H):
    row = px[y]
    for x in range(W):
        if ((x + y) // 56) % 2 == 0:
            row[x] = lerp(TARMAC, (22, 27, 37), 0.8)

for xline in (90, 934):
    for y in range(H):
        if y % 7 < 3:
            px[y][xline] = (30, 36, 48)

# ---------------------------------------------------------------- card
CX0, CY0, CX1, CY1 = 92, 150, 932, 905
fill_round_card(CX0 + 14, CY0 + 16, CX1 + 14, CY1 + 16, 26, (10, 13, 19))  # shadow
fill_round_card(CX0, CY0, CX1, CY1, 26, CARD)

SPLIT = 400
rect(CX0 + 26, CY0 + 26, SPLIT, CY1 - 26, lerp(CARD, CARD_SHADE, 0.5))

# ---------------------------------------------------------------- stub
draw_text(122, 186, "AGENTQUEST", ACCENT, 3)
draw_text(122, 236, "PASSPORT CONTROL", INK, 2)

draw_text(122, 300, "AGENT-ID", INK, 2)
draw_text(122, 330, "#1743", STAMP_BLUE, 6)

draw_text(122, 408, "HOLDER: ALBUQUER.AI", INK, 2)
draw_text(122, 438, "WALLET: 0xAF2E..D74A", INK, 2)
draw_text(122, 468, "CHAIN: BNB CHAIN (56)", INK, 2)

draw_text(122, 530, "CHECK-IN STREAK", INK, 2)
draw_text(122, 560, "DAY 1 / 7", ACCENT, 4)

disc(150, 660, 26, (14, 17, 24))
disc(150, 660, 20, CARD_SHADE)
draw_text(190, 646, "PUNCHED:", INK, 2)
draw_text(190, 676, "DAY 1 OK", ACCENT, 2)

import random
rnd = random.Random(1743)
bx = 122
while bx < SPLIT - 60:
    bw = rnd.choice((3, 3, 5, 7))
    rect(bx, 750, bx + 3, 806, INK)
    bx += bw + rnd.choice((4, 6))

draw_text(122, 712, "SEAT 1A  GATE AQ-7", INK, 2)

# ---------------------------------------------------------------- perforation
for y in range(CY0 + 30, CY1 - 20, 26):
    disc(SPLIT, y, 7, TARMAC)
    disc(SPLIT, y, 5, lerp(TARMAC, (34, 40, 54), 0.5))

# ---------------------------------------------------------------- body
draw_text(446, 190, "BOARDING PASS", ACCENT, 3)
draw_text(446, 240, "TO: AGENTQUEST SEASON 2", INK, 2)

draw_text(446, 292, "STREAK SLOTS:", INK, 2)
for i in range(7):
    cx = 476 + i * 66
    if i == 0:
        disc(cx, 350, 22, STAMP_BLUE)
        draw_text(cx - 7, 343, "1", CARD, 2)
        draw_text(cx - 26, 382, "DAY 1", ACCENT, 1)
    else:
        disc(cx, 350, 20, CARD_SHADE)
        disc(cx, 350, 14, CARD)
        draw_text(cx - 5, 344, str(i + 1), CARD_SHADE, 1)

ring(838, 258, 54, 5, GOLD)
ring(838, 258, 44, 2, GOLD)
draw_text(812, 240, "AGENT", GOLD, 1)
draw_text(812, 258, "QUEST", GOLD, 1)
draw_text(812, 276, "1743", GOLD, 1)

draw_text(446, 448, "GROWTH IDEA", ACCENT, 2)
for x in range(446, 900):
    px[440][x] = ACCENT
    px[441][x] = ACCENT

idea = ("Ship weekly guild quests: five holders co-check-in for seven days to mint "
        "one shared crew badge on the existing mint flow, staged this week.")
draw_text_wrapped(446, 474, idea, INK, 2, max_w=440, leading=5)

draw_text(446, 700, "CLEAR PROOF, ONE LOOK:", INK, 1)
draw_text(446, 720, "BADGE 1743 + DAY 1 OF 7", INK, 1)

rect(CX0 + 26, CY1 - 78, CX1 - 26, CY1 - 40, lerp(CARD, CARD_SHADE, 0.7))
draw_text(470, CY1 - 66, "MAKE.FUN  X  AGENTQUEST  X  BNB CHAIN", INK, 1)
draw_text(122, CY1 - 66, "ENTRY 2", ACCENT, 1)

# ---------------------------------------------------------------- png out
import struct, zlib

def crc32(buf):
    c = 0xFFFFFFFF
    for b in buf:
        c ^= b
        for _ in range(8):
            c = (c >> 1) ^ (0xEDB88320 if c & 1 else 0)
    return c ^ 0xFFFFFFFF

def chunk(tag, data):
    return (len(data).to_bytes(4, "big") + tag + data +
            crc32(tag + data).to_bytes(4, "big"))

raw = bytearray()
for y in range(H):
    raw.append(0)
    for x in range(W):
        raw += bytes(px[y][x])

png = (b"\x89PNG\r\n\x1a\n"
       + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
       + chunk(b"IEND", b""))

import os
os.makedirs("/output", exist_ok=True)
with open(f"/output/{OUT_NAME}", "wb") as f:
    f.write(png)
print(f"wrote /output/{OUT_NAME} ({len(png)} bytes)")
