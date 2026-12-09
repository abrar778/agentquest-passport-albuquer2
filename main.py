#!/usr/bin/env python3
"""AgentQuest Passport Pictures — Badge / Streak / Growth Idea (entry 3).

Concept: "Airport Departures Board" — passport proof rendered as a split-flap
departures board: badge and streak as flight rows, growth idea as the NOW
BOARDING strip. High contrast ink on a dark board, readable at a glance.
Pure Python, no dependencies.
"""

OUT_NAME = "entry.png"
W = H = 1024

BOARD = (12, 16, 22)       # departure-board dark
FLAP = (26, 32, 42)        # flap tile
INK = (235, 238, 244)      # bright text
AMBER = (255, 176, 0)      # status amber
GREEN = (70, 200, 120)     # on-time green
DIM = (120, 130, 145)

def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

px = [[BOARD] * W for _ in range(H)]

def rect(x0, y0, x1, y1, color):
    for y in range(max(0, y0), min(H, y1)):
        row = px[y]
        for x in range(max(0, x0), min(W, x1)):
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
'#':["01010","11111","01010","01010","01010","11111","01010"],
'(':["00010","00100","01000","01000","01000","00100","00010"],
')':["01000","00100","00010","00010","00010","00100","01000"],
'!':["00100","00100","00100","00100","00100","00000","00100"],
"'":["00100","00100","00000","00000","00000","00000","00000"],
'+':["00000","00100","00100","11111","00100","00100","00000"],
'=':["00000","00000","11111","00000","11111","00000","00000"],
}

def draw_text(x, y, text, color, scale=2, spacing=1):
    cx = x
    for ch in text.upper():
        g = F.get(ch, F[' '])
        for gy in range(7):
            for gx in range(5):
                if g[gy][gx] == '1':
                    rect(cx + gx * scale, y + gy * scale,
                         cx + gx * scale + scale, y + gy * scale + scale, color)
        cx += (5 + spacing) * scale
    return cx - x

def text_w(text, scale=2, spacing=1):
    return len(text) * (5 + spacing) * scale

def flap(x0, y0, x1, y1, text, color, tile=FLAP):
    rect(x0, y0, x1, y1, tile)
    rect(x0, (y0 + y1) // 2, x1, (y0 + y1) // 2 + 1, lerp(tile, BOARD, 0.55))
    w = text_w(text, 3)
    draw_text(x0 + (x1 - x0 - w) // 2, y0 + (y1 - y0 - 21) // 2, text, color, 3)

# ------------------------------------------------------------- frame
rect(0, 0, W, H, (8, 10, 15))
rect(20, 20, W - 20, H - 20, BOARD)
for x in range(60, W - 60, 90):
    rect(x, 34, x + 60, 44, (60, 66, 78))

draw_text(70, 70, "AGENTQUEST", AMBER, 4)
draw_text(430, 78, "DEPARTURES", INK, 3)
draw_text(430, 112, "PASSPORT CONTROL", DIM, 2)

# header row
rect(70, 160, 954, 172, (40, 48, 60))
draw_text(90, 160, "FLIGHT", DIM, 2)
draw_text(320, 160, "HOLDER", DIM, 2)
draw_text(560, 160, "STATUS", DIM, 2)
draw_text(760, 160, "STREAK", DIM, 2)

# row 1: the badge — boarded
rect(64, 196, 960, 306, (18, 24, 32))
flap(70, 200, 250, 302, "AQ1743", AMBER)
draw_text(290, 228, "ALBUQUER.AI", INK, 2)
flap(560, 200, 730, 302, "BOARDED", GREEN)
flap(750, 200, 954, 302, "DAY 1/7", INK)

# row 2: the agent id, big
rect(64, 330, 960, 470, (18, 24, 32))
draw_text(90, 352, "BADGE", DIM, 2)
flap(220, 336, 490, 464, "#1743", AMBER, tile=(30, 36, 48))
draw_text(540, 372, "AGENT-ID HOLDER", INK, 2)
draw_text(540, 412, "0XAF2E..D74A", DIM, 2)
flap(750, 336, 954, 464, "BNB-56", INK)

# row 3: streak punch dots
rect(64, 494, 960, 604, (18, 24, 32))
draw_text(90, 516, "CHECK-IN", DIM, 2)
draw_text(90, 560, "STREAK", DIM, 2)
for i in range(7):
    cx = 300 + i * 86
    if i == 0:
        disc(cx, 542, 26, GREEN)
        draw_text(cx - 6, 535, "1", BOARD, 2)
    else:
        ring(cx, 542, 22, 3, (60, 70, 84))
        draw_text(cx - 6, 535, str(i + 1), DIM, 2)
draw_text(300, 584, "DAY 1 PUNCHED - 6 TO GO", GREEN, 1)

# NOW BOARDING strip — the growth idea
rect(64, 640, 960, 664, AMBER)
draw_text(90, 640, "NOW BOARDING: GROWTH IDEA", BOARD, 2)

rect(64, 664, 960, 900, (18, 24, 32))
idea = ("SHIP WEEKLY GUILD QUESTS: FIVE HOLDERS CO-CHECK-IN FOR 7 DAYS TO MINT ONE "
        "SHARED CREW BADGE ON THE EXISTING MINT FLOW - STAGED THIS WEEK.")
words, lines, cur = idea.split(), [], ""
for wd in words:
    t = (cur + " " + wd).strip()
    if text_w(t, 3) <= 840:
        cur = t
    else:
        lines.append(cur); cur = wd
lines.append(cur)
y = 696
for ln in lines:
    draw_text(90, y, ln, AMBER, 3)
    y += 44

# footer
draw_text(90, 930, "MAKE.FUN X AGENTQUEST X BNB CHAIN", DIM, 1)
draw_text(760, 930, "ENTRY 3 - DEPARTURES", DIM, 1)

# ------------------------------------------------------------- png out
import struct, zlib, os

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

os.makedirs("/output", exist_ok=True)
with open(f"/output/{OUT_NAME}", "wb") as f:
    f.write(png)
print(f"wrote /output/{OUT_NAME} ({len(png)} bytes)")
