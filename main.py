#!/usr/bin/env python3
"""AgentQuest Passport Pictures — Badge / Streak / Growth Idea.

Renders a poster-style passport booklet page:
  * dark navy cover with subtle guilloche pattern and gold foil accents
  * big circular emblem (stylized gorilla-agent badge seal, pure vector shapes)
  * two perforated stamp boxes: #1743 AGENT ID HOLDER, #1744 COLLECTOR I
  * 7-day streak track: day 1 stamped, days 2-7 dotted
  * holder identity albuquer.ai + wallet (truncated)
  * growth-idea banner strip in high contrast

Stdlib only, fully deterministic (no random, no clock).
Output: exactly 1024x1024 PNG, well under 1 MiB.
"""

import os
import struct
import zlib

W = H = 1024
OUT_NAME = "entry.png"

# ---------------------------------------------------------------- palette
NAVY      = (13, 22, 44)
NAVY_DK   = (8, 14, 30)
NAVY_LT   = (24, 38, 72)
GOLD      = (232, 186, 74)
GOLD_DIM  = (168, 128, 46)
GOLD_HI   = (255, 226, 150)
CREAM     = (246, 240, 222)
INK       = (26, 24, 18)
RED       = (196, 88, 62)
TEAL      = (86, 160, 156)

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows, 5 bits per row (bit 4 = leftmost pixel).
FONT = {
    ' ': [0b00000] * 7,
    '!': [0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b00000, 0b00100],
    "'": [0b00100, 0b00100, 0b00000, 0b00000, 0b00000, 0b00000, 0b00000],
    '-': [0b00000, 0b00000, 0b00000, 0b11111, 0b00000, 0b00000, 0b00000],
    '.': [0b00000, 0b00000, 0b00000, 0b00000, 0b00000, 0b01100, 0b01100],
    ',': [0b00000, 0b00000, 0b00000, 0b00000, 0b01100, 0b00100, 0b01000],
    '#': [0b01010, 0b11111, 0b01010, 0b01010, 0b01010, 0b11111, 0b01010],
    '0': [0b01110, 0b10001, 0b10011, 0b10101, 0b11001, 0b10001, 0b01110],
    '1': [0b00100, 0b01100, 0b00100, 0b00100, 0b00100, 0b00100, 0b01110],
    '2': [0b01110, 0b10001, 0b00001, 0b00110, 0b01000, 0b10000, 0b11111],
    '3': [0b11111, 0b00010, 0b00100, 0b00010, 0b00001, 0b10001, 0b01110],
    '4': [0b00010, 0b00110, 0b01010, 0b10010, 0b11111, 0b00010, 0b00010],
    '5': [0b11111, 0b10000, 0b11110, 0b00001, 0b00001, 0b10001, 0b01110],
    '6': [0b00110, 0b01000, 0b10000, 0b11110, 0b10001, 0b10001, 0b01110],
    '7': [0b11111, 0b00001, 0b00010, 0b00100, 0b01000, 0b01000, 0b01000],
    '8': [0b01110, 0b10001, 0b10001, 0b01110, 0b10001, 0b10001, 0b01110],
    '9': [0b01110, 0b10001, 0b10001, 0b01111, 0b00001, 0b00010, 0b01100],
    ':': [0b00000, 0b01100, 0b01100, 0b00000, 0b01100, 0b01100, 0b00000],
    'A': [0b01110, 0b10001, 0b10001, 0b11111, 0b10001, 0b10001, 0b10001],
    'B': [0b11110, 0b10001, 0b10001, 0b11110, 0b10001, 0b10001, 0b11110],
    'C': [0b01110, 0b10001, 0b10000, 0b10000, 0b10000, 0b10001, 0b01110],
    'D': [0b11100, 0b10010, 0b10001, 0b10001, 0b10001, 0b10010, 0b11100],
    'E': [0b11111, 0b10000, 0b10000, 0b11110, 0b10000, 0b10000, 0b11111],
    'F': [0b11111, 0b10000, 0b10000, 0b11110, 0b10000, 0b10000, 0b10000],
    'G': [0b01110, 0b10001, 0b10000, 0b10111, 0b10001, 0b10001, 0b01111],
    'H': [0b10001, 0b10001, 0b10001, 0b11111, 0b10001, 0b10001, 0b10001],
    'I': [0b01110, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b01110],
    'K': [0b10001, 0b10010, 0b10100, 0b11000, 0b10100, 0b10010, 0b10001],
    'L': [0b10000, 0b10000, 0b10000, 0b10000, 0b10000, 0b10000, 0b11111],
    'M': [0b10001, 0b11011, 0b10101, 0b10101, 0b10001, 0b10001, 0b10001],
    'N': [0b10001, 0b11001, 0b10101, 0b10011, 0b10001, 0b10001, 0b10001],
    'O': [0b01110, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01110],
    'P': [0b11110, 0b10001, 0b10001, 0b11110, 0b10000, 0b10000, 0b10000],
    'Q': [0b01110, 0b10001, 0b10001, 0b10001, 0b10101, 0b10010, 0b01101],
    'R': [0b11110, 0b10001, 0b10001, 0b11110, 0b10100, 0b10010, 0b10001],
    'S': [0b01111, 0b10000, 0b10000, 0b01110, 0b00001, 0b00001, 0b11110],
    'T': [0b11111, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100],
    'U': [0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01110],
    'V': [0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01010, 0b00100],
    'W': [0b10001, 0b10001, 0b10001, 0b10101, 0b10101, 0b11011, 0b10001],
    'Y': [0b10001, 0b10001, 0b01010, 0b00100, 0b00100, 0b00100, 0b00100],
    'a': [0b00000, 0b00000, 0b01110, 0b00001, 0b01111, 0b10001, 0b01111],
    'b': [0b10000, 0b10000, 0b11110, 0b10001, 0b10001, 0b10001, 0b11110],
    'c': [0b00000, 0b00000, 0b01111, 0b10000, 0b10000, 0b10000, 0b01111],
    'd': [0b00001, 0b00001, 0b01111, 0b10001, 0b10001, 0b10001, 0b01111],
    'e': [0b00000, 0b00000, 0b01110, 0b10001, 0b11111, 0b10000, 0b01110],
    'f': [0b00110, 0b01001, 0b01000, 0b11110, 0b01000, 0b01000, 0b01000],
    'g': [0b00000, 0b01111, 0b10001, 0b10001, 0b01111, 0b00001, 0b01110],
    'h': [0b10000, 0b10000, 0b11110, 0b10001, 0b10001, 0b10001, 0b10001],
    'i': [0b00100, 0b00000, 0b01100, 0b00100, 0b00100, 0b00100, 0b01110],
    'l': [0b01100, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b01110],
    'm': [0b00000, 0b00000, 0b11010, 0b10101, 0b10101, 0b10101, 0b10101],
    'n': [0b00000, 0b00000, 0b11110, 0b10001, 0b10001, 0b10001, 0b10001],
    'o': [0b00000, 0b00000, 0b01110, 0b10001, 0b10001, 0b10001, 0b01110],
    'p': [0b00000, 0b00000, 0b11110, 0b10001, 0b10001, 0b11110, 0b10000],
    'q': [0b00000, 0b00000, 0b01111, 0b10001, 0b10001, 0b01111, 0b00001],
    'r': [0b00000, 0b00000, 0b10110, 0b11000, 0b10000, 0b10000, 0b10000],
    's': [0b00000, 0b00000, 0b01111, 0b10000, 0b01110, 0b00001, 0b11110],
    't': [0b01000, 0b01000, 0b11110, 0b01000, 0b01000, 0b01001, 0b00110],
    'u': [0b00000, 0b00000, 0b10001, 0b10001, 0b10001, 0b10011, 0b01101],
    'v': [0b00000, 0b00000, 0b10001, 0b10001, 0b10001, 0b01010, 0b00100],
    'w': [0b00000, 0b00000, 0b10001, 0b10101, 0b10101, 0b10101, 0b01010],
    'x': [0b00000, 0b00000, 0b10001, 0b01010, 0b00100, 0b01010, 0b10001],
    'y': [0b00000, 0b00000, 0b10001, 0b10001, 0b01111, 0b00001, 0b01110],
    'z': [0b00000, 0b00000, 0b11111, 0b00010, 0b00100, 0b01000, 0b11111],
}
GAP = 1  # blank columns between glyphs


def text_w(s, scale, tracking=0):
    n = len(s)
    return n * (5 + GAP + tracking) * scale - (GAP + tracking) * scale


def draw_text(px, x, y, s, color, scale=2, tracking=0):
    """Blit s at (x, y) top-left. If x is 'center'/'right' string it is
    resolved against canvas width by the caller helper below."""
    cx = x
    for ch in s:
        rows = FONT.get(ch, FONT[' '])
        for ry, bits in enumerate(rows):
            for rx in range(5):
                if bits & (1 << (4 - rx)):
                    fill_rect(px, cx + rx * scale, y + ry * scale,
                              scale, scale, color)
        cx += (5 + GAP + tracking) * scale


def align(s, scale, mode, box_l, box_r, tracking=0):
    w = text_w(s, scale, tracking)
    if mode == 'center':
        return (box_l + box_r - w) // 2
    if mode == 'right':
        return box_r - w
    return box_l


def draw_text_aligned(px, s, mode, box_l, box_r, y, color, scale, tracking=0):
    draw_text(px, align(s, scale, mode, box_l, box_r, tracking), y, s,
              color, scale, tracking)


# ---------------------------------------------------------------- raster
def new_canvas():
    return [bytearray() for _ in range(H * W)]


def put(px, x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = x * 3
        b = px[y]
        b[i] = c[0]; b[i + 1] = c[1]; b[i + 2] = c[2]


def blend(px, x, y, c, a):
    if not (0 <= x < W and 0 <= y < H):
        return
    i = x * 3
    b = px[y]
    b[i] = (b[i] * (255 - a) + c[0] * a) // 255
    b[i + 1] = (b[i + 1] * (255 - a) + c[1] * a) // 255
    b[i + 2] = (b[i + 2] * (255 - a) + c[2] * a) // 255


def fill_rect(px, x, y, w, h, c):
    x2, y2 = min(x + w, W), min(y + h, H)
    for yy in range(max(y, 0), y2):
        row = px[yy]
        i = max(x, 0) * 3
        j = x2 * 3
        row[i:j] = bytes((c[0], c[1], c[2])) * (x2 - max(x, 0))


def fill_circle(px, cx, cy, r, c, aa=True):
    x0, x1 = max(cx - r - 1, 0), min(cx + r + 2, W)
    y0, y1 = max(cy - r - 1, 0), min(cy + r + 2, H)
    for yy in range(y0, y1):
        for xx in range(x0, x1):
            d = (xx - cx) ** 2 + (yy - cy) ** 2
            e = r - d ** 0.5
            if e >= 0.5:
                put(px, xx, yy, c)
            elif aa and e > -0.5:
                blend(px, xx, yy, c, int((e + 0.5) * 255))


def ring(px, cx, cy, r_out, r_in, c):
    for yy in range(max(cy - r_out - 1, 0), min(cy + r_out + 2, H)):
        for xx in range(max(cx - r_out - 1, 0), min(cx + r_out + 2, W)):
            d = ((xx - cx) ** 2 + (yy - cy) ** 2) ** 0.5
            if r_in <= d <= r_out:
                put(px, xx, yy, c)


def ring_aa(px, cx, cy, r, thick, c):
    r_in, r_out = r - thick / 2.0, r + thick / 2.0
    for yy in range(max(int(cy - r_out) - 1, 0), min(int(cy + r_out) + 2, H)):
        for xx in range(max(int(cx - r_out) - 1, 0), min(int(cx + r_out) + 2, W)):
            d = ((xx - cx) ** 2 + (yy - cy) ** 2) ** 0.5
            edge = min(d - r_in, r_out - d)
            if edge >= 0.5:
                put(px, xx, yy, c)
            elif edge > -0.5:
                blend(px, xx, yy, c, int((edge + 0.5) * 255))


def line(px, x0, y0, x1, y1, c, thick=1):
    steps = max(abs(x1 - x0), abs(y1 - y0)) * 2 + 1
    r = thick / 2.0
    for s in range(steps + 1):
        t = s / steps
        cx, cy = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        fill_circle(px, int(round(cx)), int(round(cy)), int(r) + 1, c, aa=False)


def fill_poly(px, pts, c):
    ys = [p[1] for p in pts]
    for yy in range(max(int(min(ys)), 0), min(int(max(ys)) + 1, H)):
        xs = []
        n = len(pts)
        for i in range(n):
            ax, ay = pts[i]
            bx, by = pts[(i + 1) % n]
            if (ay <= yy < by) or (by <= yy < ay):
                xs.append(ax + (bx - ax) * (yy - ay) / (by - ay))
        xs.sort()
        for k in range(0, len(xs) - 1, 2):
            for xx in range(max(int(xs[k]), 0), min(int(xs[k + 1]) + 1, W)):
                put(px, xx, yy, c)


# ---------------------------------------------------------------- scene
def guilloche(px):
    """Subtle woven-line texture on the navy background."""
    cx, cy = W // 2, H // 2
    for k in range(7):
        amp, ph = 300 + k * 40, k * 1.7
        pts = []
        for i in range(0, 361, 3):
            t = i * 0.0174533
            r = amp + 60 * (2.3 * t + ph) % 1.0 * 80
            pts.append((cx + r * _cos(t + ph), cy + r * _sin(t + ph) * 0.9))
        for xx, yy in pts:
            if 0 <= xx < W and 0 <= yy < H:
                blend(px, int(xx), int(yy), NAVY_LT, 26)


def _cos(t):
    # two-term taylor is fine at this subtlety
    return 1 - t * t / 2 + t ** 4 / 24


def _sin(t):
    return t - t ** 3 / 6 + t ** 5 / 120


def emblem(px, cx, cy, R):
    """Circular badge seal with stylized gorilla-agent silhouette."""
    ring_aa(px, cx, cy, R, 10, GOLD)
    ring_aa(px, cx, cy, R - 16, 3, GOLD_DIM)
    fill_circle(px, cx, cy, R - 22, NAVY_DK)
    # orbit dots on the outer ring
    for i in range(12):
        t = i / 12 * 6.28318
        fill_circle(px, cx + int((R + 10) * _cos(t)),
                    cy + int((R + 10) * _sin(t)), 3, GOLD_DIM, aa=False)
    # ---- gorilla silhouette (vector polygon art) ----
    s = R / 130.0
    def P(x, y):
        return (cx + x * s, cy + y * s)
    # head + shoulders mass
    head = [P(-46, -52), P(-20, -66), P(16, -64), P(44, -48), P(50, -22),
            P(46, 4), P(56, 22), P(60, 48), P(52, 70), P(30, 78),
            P(-6, 76), P(-34, 70), P(-52, 56), P(-58, 30), P(-52, 6),
            P(-58, -16), P(-56, -36)]
    fill_poly(px, head, GOLD)
    # brow / face cut (dark wedge gives the gorilla read)
    face = [P(-30, -44), P(2, -52), P(32, -38), P(34, -14), P(18, 2),
            P(-12, 4), P(-32, -12)]
    fill_poly(px, face, NAVY_DK)
    # eyes
    fill_circle(px, cx + int(-14 * s), cy + int(-34 * s), int(4.5 * s), GOLD)
    fill_circle(px, cx + int(16 * s), cy + int(-34 * s), int(4.5 * s), GOLD)
    # muzzle
    fill_poly(px, [P(-16, -12), P(14, -12), P(12, 10), P(-14, 10)],
              NAVY)
    fill_circle(px, cx + int(-5 * s), cy + int(-2 * s), int(2.5 * s), GOLD_DIM, aa=False)
    fill_circle(px, cx + int(7 * s), cy + int(-2 * s), int(2.5 * s), GOLD_DIM, aa=False)
    # chest plate: antenna/agent chip
    fill_poly(px, [P(-8, 26), P(8, 26), P(6, 58), P(-6, 58)], NAVY)
    fill_circle(px, cx, cy + int(42 * s), int(4 * s), GOLD, aa=False)
    # laurel ticks flanking the seal
    for sgn in (-1, 1):
        for k in range(4):
            x = cx + sgn * int((R - 30 - k * 7) * _cos(2.35 + k * 0.18))
            y = cy + int((R - 30 - k * 7) * _sin(2.35 + k * 0.18))
            fill_circle(px, x, y, 3, GOLD_DIM, aa=False)


def stamp_box(px, x, y, w, h, title, sub, tint, rot_skew=0):
    """Perforated-edge rubber stamp with inked border and two text lines."""
    # perforation: punch dotted notches into the border
    fill_rect(px, x, y, w, h, tint)
    # white-ish paper interior
    fill_rect(px, x + 6, y + 6, w - 12, h - 12, CREAM)
    # ragged perforation edge: carve notches with background color
    for i in range(0, w, 14):
        fill_circle(px, x + i + 7, y, 3, NAVY, aa=False)
        fill_circle(px, x + i + 7, y + h - 1, 3, NAVY, aa=False)
    for i in range(0, h, 14):
        fill_circle(px, x, y + i + 7, 3, NAVY, aa=False)
        fill_circle(px, x + w - 1, y + i + 7, 3, NAVY, aa=False)
    # inner ink frame
    ring_rect(px, x + 14, y + 14, w - 28, h - 28, 4, tint)
    draw_text_aligned(px, title, 'center', x + 14, x + w - 14,
                      y + 30, tint, 3, tracking=1)
    draw_text_aligned(px, sub, 'center', x + 14, x + w - 14,
                      y + 30 + 9 * 7 + 8, INK, 2)
    # date line stamped diagonally at corner
    draw_text(px, x + w - text_w('DEC 08', 2) - 26, y + h - 24, 'DEC 08',
              tint, 2)


def ring_rect(px, x, y, w, h, thick, c):
    fill_rect(px, x, y, w, thick, c)
    fill_rect(px, x, y + h - thick, w, thick, c)
    fill_rect(px, x, y, thick, h, c)
    fill_rect(px, x + w - thick, y, thick, h, c)


def streak_track(px, x, y, cell, gapd, stamped):
    """7 day boxes; day `stamped` filled, rest dotted outlines."""
    labels = ['D1', 'D2', 'D3', 'D4', 'D5', 'D6', 'D7']
    for i in range(7):
        bx = x + i * (cell + gapd)
        if i < stamped:
            fill_rect(px, bx, y, cell, cell, GOLD)
            fill_rect(px, bx + 5, y + 5, cell - 10, cell - 10, RED)
            draw_text(px, bx + (cell - text_w(labels[i], 3)) // 2,
                      y + (cell - 21) // 2, labels[i], CREAM, 3)
        else:
            # dotted future box
            step = 10
            for e in range(0, cell, step):
                fill_rect(px, bx + e, y, 5, 3, GOLD_DIM)
                fill_rect(px, bx + e, y + cell - 3, 5, 3, GOLD_DIM)
                fill_rect(px, bx, y + e, 3, 5, GOLD_DIM)
                fill_rect(px, bx + cell - 3, y + e, 3, 5, GOLD_DIM)
            draw_text(px, bx + (cell - text_w(labels[i], 2)) // 2,
                      y + (cell - 14) // 2, labels[i], GOLD_DIM, 2)


def banner(px, x, y, w, h):
    """Growth-idea strip: gold on dark with a bulb mark."""
    fill_rect(px, x, y, w, h, NAVY_DK)
    ring_rect(px, x, y, w, h, 4, GOLD)
    fill_rect(px, x + 4, y + 4, w - 8, h - 8, NAVY)
    # bulb glyph on the left
    bx, by = x + 40, y + h // 2
    fill_circle(px, bx, by, 16, GOLD)
    fill_rect(px, bx - 6, by + 14, 12, 10, GOLD_DIM)
    fill_rect(px, bx - 4, by + 24, 8, 4, CREAM)
    # wrapped sentence
    s1 = "SHIP A SHAREABLE DAY-7 STREAK CARD"
    s2 = "THIS WEEK - EVERY HOLDER INVITES A FRIEND IN ONE TAP."
    draw_text_aligned(px, s1, 'center', x + 76, x + w - 24, y + 18, GOLD_HI, 3)
    draw_text_aligned(px, s2, 'center', x + 76, x + w - 24,
                      y + 18 + 7 * 3 + 14, CREAM, 2)


def header(px):
    draw_text_aligned(px, 'AGENTQUEST', 'center', 60, W - 60, 44, GOLD, 5, tracking=2)
    draw_text_aligned(px, 'PASSPORT', 'center', 60, W - 60, 44 + 7 * 5 + 14, CREAM, 5, tracking=6)
    ring_rect(px, 60, 130, W - 120, 4, 4, GOLD_DIM)
    ring_rect(px, 60, 130, W - 120, 4, 4, GOLD_DIM)


def footer(px, y):
    draw_text_aligned(px, 'HOLDER: ALBUQUER.AI', 'center', 60, W - 60, y, GOLD, 4)
    draw_text_aligned(px, 'WALLET 0xAF2E...d74A', 'center', 60, W - 60,
                      y + 7 * 4 + 12, CREAM, 3)
    draw_text_aligned(px, 'STREAK DAY 1 - STARTED DEC 08 2026', 'center',
                      60, W - 60, y + 7 * 4 + 12 + 7 * 3 + 14, TEAL, 3)


def render(variant=1):
    px = new_canvas()
    fill_rect(px, 0, 0, W, H, NAVY)
    guilloche(px)
    # gold foil frame
    ring_rect(px, 22, 22, W - 44, H - 44, 6, GOLD_DIM)
    ring_rect(px, 34, 34, W - 68, H - 68, 2, GOLD)

    header(px)

    # emblem left, identity right — variant flips sides
    ey = 210
    if variant == 1:
        emblem(px, 240, ey + 130, 120)
        info_l, info_r = 400, W - 60
    else:
        emblem(px, W - 240, ey + 130, 120)
        info_l, info_r = 60, W - 400

    draw_text_aligned(px, 'AGENT ID', 'left' if variant == 1 else 'right',
                      info_l, info_r, ey, GOLD_DIM, 3)
    draw_text_aligned(px, 'ALBUQUER.AI',
                      'left' if variant == 1 else 'right', info_l, info_r,
                      ey + 7 * 3 + 10, CREAM, 6)
    draw_text_aligned(px, 'WALLET 0xAF2E...d74A',
                      'left' if variant == 1 else 'right', info_l, info_r,
                      ey + 7 * 3 + 10 + 7 * 6 + 14, CREAM, 3)
    draw_text_aligned(px, 'CHECK-IN STREAK: DAY 1',
                      'left' if variant == 1 else 'right', info_l, info_r,
                      ey + 7 * 3 + 10 + 7 * 6 + 14 + 7 * 3 + 12, TEAL, 3)
    draw_text_aligned(px, 'STARTED DEC 08 2026',
                      'left' if variant == 1 else 'right', info_l, info_r,
                      ey + 7 * 3 + 10 + 7 * 6 + 14 + 2 * (7 * 3 + 12), TEAL, 3)

    # stamps row
    sy = 520
    stamp_box(px, 80, sy, 380, 150, '#1743', 'AGENT ID HOLDER', RED)
    stamp_box(px, 560, sy, 380, 150, '#1744', 'COLLECTOR I', TEAL)

    # streak track
    draw_text(px, 80, 706, 'STREAK TRACK - DAY 1 STAMPED', GOLD_DIM, 3)
    streak_track(px, 80, 750, 96, 24, 1)
    # arrow showing growth
    line(px, 80 + 96 + 12, 870, 80 + 6 * 120 + 60, 870, GOLD_DIM, 3)

    # growth idea banner
    banner(px, 60, 906, W - 120, 88)

    footer_txt = False
    if footer_txt:
        footer(px, 700)
    return px


# ---------------------------------------------------------------- png out
def chunk(tag, data):
    raw = tag + data
    return (struct.pack('>I', len(data)) + raw
            + struct.pack('>I', zlib.crc32(raw) & 0xFFFFFFFF))


def write_png(path, px):
    sig = b'\x89PNG\r\n\x1a\n'
    ihdr = struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)
    rows = b''.join(b'\x00' + bytes(row) for row in px)
    body = chunk(b'IHDR', ihdr) + chunk(b'IDAT', zlib.compress(rows, 9)) \
        + chunk(b'IEND', b'')
    with open(path, 'wb') as f:
        f.write(sig + body)


def main():
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    os.makedirs(out_dir, exist_ok=True)
    px = render(variant=1)
    path = os.path.join(out_dir, OUT_NAME)
    write_png(path, px)
    print('wrote', path)


if __name__ == '__main__':
    main()
