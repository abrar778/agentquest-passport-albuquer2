#!/usr/bin/env python3
"""AgentQuest Passport Pictures — Badge / Streak / Growth Idea (entry 4).

Concept: "Holographic Passport Card" — the passport is a physical card floating in
3D perspective over a deep-space vault, lit by a key light and a cool rim light.
The badge is a struck 3D medal with bevel and specular streak, the streak is a row
of embossed punch studs with depth, the growth idea sits on a frosted-glass strip.
Everything is shaded per pixel: lambert diffuse + specular + rim + soft shadow.
Pure Python, no dependencies.
"""

OUT_NAME = "entry.png"
W = H = 1024

import math

# ---------------------------------------------------------------- tiny 3D math
def normalize(v):
    l = math.sqrt(v[0] ** 2 + v[1] ** 2 + v[2] ** 2) or 1.0
    return (v[0] / l, v[1] / l, v[2] / l)

KEY = normalize((0.45, -0.7, 0.55))      # warm key light, upper right front
RIM = normalize((-0.6, 0.35, -0.5))      # cool rim from behind-left
VIEW = (0.0, 0.0, 1.0)

def lambert(n, light):
    return max(0.0, n[0] * light[0] + n[1] * light[1] + n[2] * light[2])

def specular(n, light, power=24):
    # half-vector between view and light
    hv = normalize((light[0], light[1], light[2] + 1.0))
    d = n[0] * hv[0] + n[1] * hv[1] + n[2] * hv[2]
    return max(0.0, d) ** power

# ---------------------------------------------------------------- pixel canvas
img = [[None] * W for _ in range(H)]   # each cell: (r, g, b) or None = background

def put(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        img[y][x] = color

def shade(base, n, extra_spec=1.0, rim_strength=0.35):
    """Base colour lit by key + rim; n is a unit normal."""
    n = normalize(n)
    diff = lambert(n, KEY)
    spec = specular(n, KEY) * extra_spec
    rim = lambert(n, RIM) * rim_strength
    out = []
    for i in range(3):
        c = base[i] * (0.28 + 0.72 * diff) + 255 * spec * 0.9 + rim * 90
        out.append(int(max(0, min(255, c))))
    return tuple(out)

def sphere(cx, cy, rad, base, z=0.0, squash=1.0):
    """A lit ball (or ellipsoid via squash) with soft ground shadow."""
    # soft shadow first, painter order
    for py in range(int(cy + rad * 0.55), int(cy + rad * 1.5)):
        for px_ in range(int(cx - rad * 1.4), int(cx + rad * 1.4) + 1):
            if 0 <= px_ < W and 0 <= py < H and img[py][px_] is not None:
                d = math.hypot(px_ - cx, py - (cy + rad * 0.9))
                if d < rad * 1.25:
                    r, g, b = img[py][px_]
                    k = max(0.0, 1 - d / (rad * 1.25)) * 0.45
                    img[py][px_] = (int(r * (1 - k)), int(g * (1 - k)), int(b * (1 - k)))
    for py in range(int(cy - rad * squash), int(cy + rad * squash) + 1):
        for px_ in range(int(cx - rad), int(cx + rad) + 1):
            nx = (px_ - cx) / rad
            ny = (py - cy) / (rad * squash)
            d = nx * nx + ny * ny
            if d <= 1.0:
                nz = math.sqrt(max(0.0, 1.0 - d))
                put(px_, py, shade(base, (nx, ny, nz * 1.4 + 0.25)))

def box3d(x0, y0, x1, y1, depth, base, tilt=0.0):
    """An extruded slab: front face lit flat-ish, bottom/right edge darker bevel,
    top/left edge catching the key light."""
    n_front = (0.0, math.sin(tilt), math.cos(tilt))
    for py in range(max(0, y0), min(H, y1)):
        for px_ in range(max(0, x0), min(W, x1)):
            put(px_, py, shade(base, n_front, 0.35))
    # side bevels
    for py in range(y1, y1 + depth):
        t = (py - y1) / max(1, depth)
        col = tuple(int(base[i] * (0.45 - 0.2 * t)) for i in range(3))
        for px_ in range(x0, x1):
            put(px_, py, col)
    for px_ in range(x1, x1 + depth):
        t = (px_ - x1) / max(1, depth)
        col = tuple(int(base[i] * (0.5 - 0.2 * t)) for i in range(3))
        for py in range(y0, y1 + depth):
            put(px_, py, col)
    # top highlight
    for px_ in range(x0, x1):
        col = tuple(int(min(255, base[i] * (0.9 + 0.5 * (1 - abs(px_ - (x0 + x1) / 2) / max(1, (x1 - x0) / 2))))) for i in range(3))
        put(px_, y0 - 1, col)

def ring3d(cx, cy, rad, thick, base, squash=1.0):
    """A torus-ish ring rendered with a normal that tilts around the band."""
    for py in range(int(cy - (rad + thick) * squash), int(cy + (rad + thick) * squash) + 1):
        for px_ in range(int(cx - rad - thick), int(cx + rad + thick) + 1):
            nx = (px_ - cx) / rad
            ny = (py - cy) / (rad * squash)
            d = math.sqrt(nx * nx + ny * ny)
            if abs(d - 1.0) < thick / rad:
                # band normal points outward with a bit of front-facing curve
                ang = math.atan2(ny, nx)
                n = (math.cos(ang) * 0.85, math.sin(ang) * 0.6 * squash, 0.55)
                put(px_, py, shade(base, n, 0.8))

def star3d(cx, cy, r_out, r_in, points, base):
    """Extruded star medal: each arm gets a directional shade."""
    for py in range(int(cy - r_out - 3), int(cy + r_out + 3)):
        for px_ in range(int(cx - r_out - 3), int(cx + r_out + 3)):
            dx, dy = px_ - cx, py - cy
            ang = math.atan2(dy, dx)
            r = math.hypot(dx, dy)
            seg = (ang + math.pi) / (2 * math.pi) * points * 2
            frac = seg - math.floor(seg)
            rr = r_in + (r_out - r_in) * (frac if frac < 1 else 0) if math.floor(seg) % 2 == 0 else r_in * 0.92
            if r <= rr:
                n = (dx / r_out * 0.5, dy / r_out * 0.5, 0.85)
                put(px_, py, shade(base, n, 0.9))

def stamp_text(x, y, text, color, scale=2, spacing=1):
    """Text stamped into the surface: each glyph pixel darkened by depth, with a
    1px emboss highlight below-right — engraved, not painted."""
    gx0 = x
    for ch in text.upper():
        g = F.get(ch, F[' '])
        for gy in range(7):
            for gxi in range(5):
                if g[gy][gxi] == '1':
                    px_, py = gx0 + gxi * scale, y + gy * scale
                    for sy in range(scale):
                        for sx in range(scale):
                            xx, yy = px_ + sx, py + sy
                            if 0 <= xx < W and 0 <= yy < H and img[yy][xx] is not None:
                                r, g_, b = img[yy][xx]
                                img[yy][xx] = (int(r * 0.35 + color[0] * 0.65),
                                               int(g_ * 0.35 + color[1] * 0.65),
                                               int(b * 0.35 + color[2] * 0.65))
                                # emboss catch
                                if sy == scale - 1 and yy + 1 < H and img[yy + 1][xx] is not None:
                                    r2, g2, b2 = img[yy + 1][xx]
                                    img[yy + 1][xx] = (min(255, r2 + 28), min(255, g2 + 28), min(255, b2 + 28))
        gx0 += (5 + spacing) * scale
    return gx0 - x

def text_w(text, scale=2, spacing=1):
    return len(text) * (5 + spacing) * scale

# ---------------------------------------------------------------- the font (5x7)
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
'Z':["11111","00001","00010","00100","01000","01000","11111"],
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

# ---------------------------------------------------------------- background: vault depth
# Deep radial gradient floor-to-dark with a subtle grid receding — parallax vault wall.
for py in range(H):
    t = py / H
    base = (int(14 + 10 * (1 - t)), int(16 + 12 * (1 - t)), int(24 + 18 * (1 - t)))
    for px_ in range(W):
        # radial falloff from card center for a vignette
        d = math.hypot((px_ - W / 2) / W, (py - H / 2) / H)
        v = max(0.0, 1.0 - d * 1.35)
        r = int(base[0] * (0.55 + 0.45 * v))
        g = int(base[1] * (0.55 + 0.45 * v))
        b = int(base[2] * (0.55 + 0.45 * v))
        # faint vault grid, receding lines
        if py % 64 == 0 and 120 < py < 980:
            r, g, b = int(r * 1.5) , int(g * 1.5), int(b * 1.6)
        if (px_ - py * 2) % 96 == 0:
            r, g, b = r + 4, g + 5, b + 8
        img[py][px_] = (min(255, r), min(255, g), min(255, b))

# ---------------------------------------------------------------- the passport card, tilted in 3D
# Card is a parallelogram: perspective via per-row x-shift (keystone) + per-pixel shading.
CARD = (26, 34, 48)          # card body, cool navy-steel
EDGE = (60, 74, 98)
CY0, CY1 = 150, 880          # card vertical span
KEYSTONE = 46                # top edge narrower than bottom → 3D tilt
SHINE_X = 0.36               # glass sheen diagonal position

def card_x_span(py):
    t = (py - CY0) / (CY1 - CY0)
    inset = int(KEYSTONE * (1 - t))     # narrow at top, wide at bottom
    return 150 + inset, W - 150 - inset

# drop shadow under the card
for py in range(CY1, CY1 + 90):
    t = (py - CY1) / 90
    span0, span1 = card_x_span(CY1 - 1)
    grow = int(40 * (1 - t))
    for px_ in range(span0 - grow, span1 + grow):
        if 0 <= px_ < W and 0 <= py < H and img[py][px_] is not None:
            r, g, b = img[py][px_]
            k = (1 - t) * 0.55
            img[py][px_] = (int(r * (1 - k)), int(g * (1 - k)), int(b * (1 - k)))

# card body with per-pixel tilt shading + glass sheen
for py in range(CY0, CY1):
    span0, span1 = card_x_span(py)
    ty = (py - CY0) / (CY1 - CY0)
    for px_ in range(span0, span1):
        # surface normal tilted by keystone (top leans back)
        n = (0.0, -0.42 * (1 - ty), 0.91)
        # diagonal glass sheen band
        sheen_d = (px_ - W * 0.5 + (py - CY0) * 0.9) / (W * 0.62)
        sheen = max(0.0, 1.0 - abs(sheen_d - 0.62) * 2.6) ** 3 * 0.55
        c = shade(CARD, n, 0.25 + sheen * 1.6, 0.3)
        if sheen > 0.03:
            c = tuple(min(255, int(c[i] + 60 * sheen)) for i in range(3))
        img[py][px_] = c
    # card edge bevels
    for k in range(3):
        ec = shade(EDGE, (-0.6, 0, 0.7), 0.4)
        img[py][span0 + k] = ec
        ec2 = shade(EDGE, (0.6, 0, 0.7), 0.25)
        img[py][span1 - 1 - k] = ec2

# card top rim catches light
span0t, span1t = card_x_span(CY0)
for px_ in range(span0t, span1t):
    img[CY0][px_] = shade((90, 110, 140), (0, -0.8, 0.6), 1.2)

# ---------------------------------------------------------------- badge medal (3D coin, upper-left of card)
MEDAL_CX, MEDAL_CY, MEDAL_R = 278, 396, 92
GOLD = (196, 148, 44)
GOLD_DK = (120, 84, 20)

# medal shadow on card
for py in range(MEDAL_CY + 40, MEDAL_CY + 150):
    for px_ in range(MEDAL_CX - 130, MEDAL_CX + 150):
        if img[py][px_] is not None:
            d = math.hypot(px_ - (MEDAL_CX + 22), py - (MEDAL_CY + 30))
            if d < 120:
                r, g, b = img[py][px_]
                k = max(0.0, 1 - d / 120) * 0.5
                img[py][px_] = (int(r * (1 - k)), int(g * (1 - k)), int(b * (1 - k)))

# medal rim (raised ring)
ring3d(MEDAL_CX, MEDAL_CY, MEDAL_R - 12, 14, GOLD, 1.0)
# medal face (dome)
sphere(MEDAL_CX, MEDAL_CY, MEDAL_R - 22, (222, 176, 64), squash=1.0)
# inner ring engraving
ring3d(MEDAL_CX, MEDAL_CY, MEDAL_R - 44, 5, GOLD_DK, 1.0)
# star emblem
star3d(MEDAL_CX, MEDAL_CY, 44, 18, 5, (150, 96, 30))
# medal text
# number banner across the dome (dark plate for contrast)
for py in range(MEDAL_CY - 16, MEDAL_CY + 16):
    for px_ in range(MEDAL_CX - 64, MEDAL_CX + 64):
        if img[py][px_] is not None:
            r, g, b = img[py][px_]
            img[py][px_] = (int(r * 0.35), int(g * 0.3), int(b * 0.25))
stamp_text(MEDAL_CX - 46, MEDAL_CY - 12, "1743", (255, 224, 140), 3)

# ---------------------------------------------------------------- streak studs (embossed punch row)
STUD_Y = 520
STUD_R = 30
for i in range(7):
    sx = 262 + i * 92
    if i == 0:
        # punched-in: dark hole with lit bottom rim (light from above)
        sphere(sx, STUD_Y, STUD_R, (14, 18, 26), squash=1.0)
        ring3d(sx, STUD_Y, STUD_R + 3, 5, (210, 170, 70), 1.0)
        stamp_text(sx - 5, STUD_Y - 8, "1", (240, 210, 120), 2)
    else:
        # embossed stud waiting
        sphere(sx, STUD_Y, STUD_R - 4, (96, 114, 142), squash=1.0)
        ring3d(sx, STUD_Y, STUD_R - 2, 3, (110, 128, 156), 1.0)
        stamp_text(sx - 5, STUD_Y - 8, str(i + 1), (18, 24, 34), 2)
stamp_text(190, STUD_Y + 62, "DAY 1 CHECKED-IN - 6 TO GO", (214, 186, 110), 2)

# ---------------------------------------------------------------- glass strip: growth idea
STRIP_Y0, STRIP_Y1 = 620, 806
spanA0, _ = card_x_span(STRIP_Y0)
_, spanB1 = card_x_span(STRIP_Y1)
GLASS = (40, 56, 78)
for py in range(STRIP_Y0, STRIP_Y1):
    span0, span1 = card_x_span(py)
    for px_ in range(span0 + 14, span1 - 14):
        n = (0.0, -0.35, 0.94)
        c = shade(GLASS, n, 0.5, 0.4)
        # horizontal sheen
        sheen = max(0.0, 1.0 - abs((py - STRIP_Y0) / (STRIP_Y1 - STRIP_Y0) - 0.42) * 4.5) ** 1.6
        c = tuple(min(255, int(c[i] + 34 * sheen)) for i in range(3))
        img[py][px_] = c
# strip top glow edge
for px_ in range(spanA0 + 14, spanB1 - 14):
    img[STRIP_Y0][px_] = (120, 170, 220)

IDEA = ("SHIP WEEKLY GUILD QUESTS: FIVE HOLDERS CO-CHECK-IN FOR 7 DAYS "
        "TO MINT ONE SHARED CREW BADGE ON THE EXISTING MINT FLOW - STAGED THIS WEEK.")
# headline chip
chip_y = STRIP_Y0 + 18
stamp_text(spanA0 + 34, chip_y, "NOW BOARDING: GROWTH IDEA", (150, 200, 250), 2)
words, lines, cur = IDEA.split(), [], ""
for wd in words:
    t = (cur + " " + wd).strip()
    if text_w(t, 2) <= 620:
        cur = t
    else:
        lines.append(cur); cur = wd
lines.append(cur)
yy = chip_y + 30
for ln in lines:
    stamp_text(spanA0 + 34, yy, ln, (235, 242, 250), 2)
    yy += 26

# ---------------------------------------------------------------- header text on card
span0h, _ = card_x_span(190)
stamp_text(span0h + 30, 190, "AGENTQUEST", (250, 200, 90), 4)
stamp_text(span0h + 30, 238, "PASSPORT / ALBUQUER.AI", (190, 225, 255), 2)
stamp_text(span0h + 30, 268, "0XAF2E..D74A - BNB-56", (160, 185, 215), 2)

# badge count chips right of medal
_, spanR = card_x_span(330)
stamp_text(spanR - 330, 300, "COLLECTOR I", (250, 200, 90), 2)
stamp_text(spanR - 330, 330, "#1744", (235, 242, 250), 3)

# footer
_, spanF = card_x_span(CY1 - 40)
stamp_text(spanF - 560, CY1 - 40, "MAKE.FUN X AGENTQUEST X BNB CHAIN", (110, 130, 160), 1)

# ---------------------------------------------------------------- PNG out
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
        c = img[y][x] or (0, 0, 0)
        raw += bytes(c)

png = (b"\x89PNG\r\n\x1a\n"
       + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
       + chunk(b"IEND", b""))

os.makedirs("/output", exist_ok=True)
with open(f"/output/{OUT_NAME}", "wb") as f:
    f.write(png)
print(f"wrote /output/{OUT_NAME} ({len(png)} bytes)")
