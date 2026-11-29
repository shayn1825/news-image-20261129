#!/usr/bin/env python3
"""news-image-20261129: one image summing up Sunday 29 November 2026.

Deterministic Python 3 stdlib-only renderer. It draws a newspaper
front page -- masthead, one lead story, six story cards, one wide
sport card and a source footer -- with a hand-written 5x7 bitmap
font (glyphs stored as rows of '0'/'1' strings), geometric
pictograms drawn from lines, circles and polygons, and a
hand-written PNG encoder (zlib + struct + CRC32). No network, no
randomness, no clock: two runs write identical bytes.

The eight stories were researched live on 29 November 2026 from
Reuters, Al Jazeera/AFP, The Hindu, India Today and the Glasgow
Times. Every story either happened or was first reported on
29 November 2026.
"""

import math
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- font
# 5 wide x 7 tall. Each glyph is 7 rows of five '0'/'1' characters.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '>': ("10000", "01000", "00100", "00010", "00100", "01000", "10000"),
    '<': ("00001", "00010", "00100", "01000", "00100", "00010", "00001"),
    '•': ("00000", "00000", "01100", "01100", "00000", "00000", "00000"),
}

# ---------------------------------------------------------------- canvas
PAPER = (247, 241, 227)
INK = (26, 26, 46)
NAVY = (20, 33, 61)
RED = (193, 18, 31)
GOLD = (233, 180, 76)
TEAL = (15, 118, 110)
GREY = (68, 68, 78)
LIGHT = (214, 206, 188)
WHITE = (255, 255, 255)
ORANGE = (194, 92, 16)
PURPLE = (98, 58, 138)
SLATE = (52, 84, 110)


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.buf = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i], self.buf[i + 1], self.buf[i + 2] = c

    def fill_rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.buf[i], self.buf[i + 1], self.buf[i + 2] = c

    def rect(self, x, y, w, h, c, t=1):
        self.fill_rect(x, y, w, t, c)
        self.fill_rect(x, y + h - t, w, t, c)
        self.fill_rect(x, y, t, h, c)
        self.fill_rect(x + w - t, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            for a in range(t):
                for b in range(t):
                    self.px(x0 + a, y0 + b, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, c, filled=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if filled:
                    if d <= r * r:
                        self.px(xx, yy, c)
                else:
                    if r * r - 2 * r <= d <= r * r:
                        self.px(xx, yy, c)

    def ring(self, cx, cy, r, c, t=3):
        for k in range(t):
            self.disc(cx, cy, r - k, c, filled=False)

    def ellipse(self, cx, cy, rx, ry, c, rot=0.0, t=3):
        n = 72
        prev = None
        for i in range(n + 1):
            a = 2 * math.pi * i / n
            x = rx * math.cos(a)
            y = ry * math.sin(a)
            xr = x * math.cos(rot) - y * math.sin(rot)
            yr = x * math.sin(rot) + y * math.cos(rot)
            p = (int(round(cx + xr)), int(round(cy + yr)))
            if prev is not None:
                self.line(prev[0], prev[1], p[0], p[1], c, t)
            prev = p

    def poly(self, pts, c):
        # scanline fill of a simple polygon
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    t = (y - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                for x in range(int(xs[k]), int(xs[k + 1]) + 1):
                    self.px(x, y, c)

    def text(self, x, y, s, scale, c):
        cx = x
        for ch in s:
            g = FONT.get(ch, FONT['?'])
            for r in range(7):
                row = g[r]
                for col in range(5):
                    if row[col] == '1':
                        self.fill_rect(cx + col * scale, y + r * scale,
                                       scale, scale, c)
            cx += 6 * scale
        return cx

    def text_w(self, s, scale):
        return len(s) * 6 * scale - scale

    def para(self, x, y, s, scale, c, max_w, pitch):
        words = s.split(' ')
        lines, cur = [], ''
        for wd in words:
            trial = (cur + ' ' + wd).strip()
            if self.text_w(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        yy = y
        for ln in lines:
            self.text(x, yy, ln, scale, c)
            yy += pitch
        return yy


# ---------------------------------------------------------------- icons
def icon_ballot(cv, bx, by, s, c):
    # ballot box with a paper going in and a tick
    cv.rect(bx + int(s * .12), by + int(s * .42), int(s * .76), int(s * .46), c, 4)
    cv.fill_rect(bx + int(s * .30), by + int(s * .36), int(s * .40), 6, c)
    cv.fill_rect(bx + int(s * .38), by + int(s * .06), int(s * .24), int(s * .34), WHITE)
    cv.rect(bx + int(s * .38), by + int(s * .06), int(s * .24), int(s * .34), c, 3)
    cv.line(bx + int(s * .42), by + int(s * .20), bx + int(s * .47), by + int(s * .27), c, 3)
    cv.line(bx + int(s * .47), by + int(s * .27), bx + int(s * .58), by + int(s * .10), c, 3)
    cv.line(bx + int(s * .24), by + int(s * .68), bx + int(s * .36), by + int(s * .78), c, 4)
    cv.line(bx + int(s * .36), by + int(s * .78), bx + int(s * .62), by + int(s * .52), c, 4)


def icon_atom(cv, bx, by, s, c):
    cx, cy = bx + s // 2, by + s // 2
    cv.ellipse(cx, cy, int(s * .42), int(s * .16), c, 0.0)
    cv.ellipse(cx, cy, int(s * .42), int(s * .16), c, math.pi / 3)
    cv.ellipse(cx, cy, int(s * .42), int(s * .16), c, -math.pi / 3)
    cv.disc(cx, cy, int(s * .07), c)


def icon_tanker(cv, bx, by, s, c):
    # hull + containers + a spiked mine above
    cv.poly([(bx + int(s * .05), by + int(s * .62)),
             (bx + int(s * .95), by + int(s * .62)),
             (bx + int(s * .82), by + int(s * .86)),
             (bx + int(s * .18), by + int(s * .86))], c)
    cv.fill_rect(bx + int(s * .14), by + int(s * .42), int(s * .18), int(s * .20), c)
    cv.fill_rect(bx + int(s * .36), by + int(s * .42), int(s * .18), int(s * .20), c)
    cv.fill_rect(bx + int(s * .58), by + int(s * .42), int(s * .18), int(s * .20), c)
    cv.fill_rect(bx + int(s * .78), by + int(s * .34), int(s * .08), int(s * .28), c)
    mx, my, mr = bx + int(s * .82), by + int(s * .16), int(s * .09)
    cv.disc(mx, my, mr, c)
    for k in range(8):
        a = math.pi * k / 4
        cv.line(mx, my, int(mx + math.cos(a) * (mr + 7)),
                int(my + math.sin(a) * (mr + 7)), c, 2)


def icon_jet(cv, bx, by, s, c):
    cx, cy = bx + s // 2, by + s // 2
    cv.poly([(bx + int(s * .06), cy), (bx + int(s * .88), cy - int(s * .10)),
             (bx + int(s * .96), cy), (bx + int(s * .88), cy + int(s * .10))], c)
    cv.poly([(bx + int(s * .42), cy - int(s * .06)),
             (bx + int(s * .58), cy - int(s * .38)),
             (bx + int(s * .68), cy - int(s * .06))], c)
    cv.poly([(bx + int(s * .42), cy + int(s * .06)),
             (bx + int(s * .58), cy + int(s * .38)),
             (bx + int(s * .68), cy + int(s * .06))], c)
    cv.poly([(bx + int(s * .10), cy - int(s * .04)),
             (bx + int(s * .20), cy - int(s * .26)),
             (bx + int(s * .28), cy - int(s * .04))], c)
    cv.line(bx + int(s * .02), cy - int(s * .16), bx + int(s * .30), cy - int(s * .16), c, 2)
    cv.line(bx + int(s * .02), cy + int(s * .16), bx + int(s * .30), cy + int(s * .16), c, 2)


def icon_blast(cv, bx, by, s, c):
    # starburst: an air strike / explosion, reads at small size
    cx, cy = bx + s // 2, by + s // 2
    pts = []
    for k in range(24):
        a = math.pi * k / 12
        r = int(s * .46) if k % 2 == 0 else int(s * .18)
        pts.append((cx + int(r * math.cos(a)), cy + int(r * math.sin(a))))
    cv.poly(pts, c)
    cv.disc(cx, cy, int(s * .10), WHITE)


def icon_venn(cv, bx, by, s, c):
    cx, cy = bx + s // 2, by + s // 2
    r = int(s * .30)
    cv.ring(cx - r // 2, cy, r, c, 4)
    cv.ring(cx + r // 2, cy, r, c, 4)


def icon_shield(cv, bx, by, s, c):
    cx = bx + s // 2
    cv.poly([(bx + int(s * .18), by + int(s * .12)),
             (bx + int(s * .82), by + int(s * .12)),
             (bx + int(s * .82), by + int(s * .52)),
             (cx, by + int(s * .92)),
             (bx + int(s * .18), by + int(s * .52))], c)
    cv.disc(cx, by + int(s * .36), int(s * .12), WHITE)
    cv.poly([(cx - int(s * .07), by + int(s * .42)),
             (cx + int(s * .07), by + int(s * .42)),
             (cx + int(s * .12), by + int(s * .64)),
             (cx - int(s * .12), by + int(s * .64))], WHITE)
    cv.line(bx + int(s * .30), by + int(s * .20), bx + int(s * .44), by + int(s * .34), WHITE, 3)
    cv.line(bx + int(s * .44), by + int(s * .34), bx + int(s * .38), by + int(s * .48), WHITE, 3)


def icon_quake(cv, bx, by, s, c):
    cv.fill_rect(bx + int(s * .10), by + int(s * .42), int(s * .20), int(s * .44), c)
    cv.fill_rect(bx + int(s * .38), by + int(s * .28), int(s * .20), int(s * .58), c)
    cv.fill_rect(bx + int(s * .66), by + int(s * .50), int(s * .20), int(s * .36), c)
    pts = [(bx + int(s * .30), by + int(s * .10)), (bx + int(s * .44), by + int(s * .34)),
           (bx + int(s * .34), by + int(s * .52)), (bx + int(s * .52), by + int(s * .72)),
           (bx + int(s * .44), by + int(s * .90))]
    for a, b in zip(pts, pts[1:]):
        cv.line(a[0], a[1], b[0], b[1], RED, 4)
    cv.line(bx + int(s * .04), by + int(s * .90), bx + int(s * .96), by + int(s * .90), c, 3)


def icon_tennis(cv, bx, by, s, c):
    cx, cy = bx + s // 2, by + s // 2
    r = int(s * .40)
    cv.disc(cx, cy, r, c)
    cv.disc(cx, cy, r - 4, GOLD)
    # two curved seams
    for sgn in (1, -1):
        prev = None
        for i in range(41):
            t = i / 40.0
            a = -1.1 + t * 2.2
            x = cx + sgn * int(r * 0.55 * math.cos(a))
            y = cy + int(r * math.sin(a))
            if prev is not None:
                cv.line(prev[0], prev[1], x, y, c, 3)
            prev = (x, y)


ICONS = {
    'ballot': icon_ballot, 'atom': icon_atom, 'tanker': icon_tanker,
    'jet': icon_jet, 'blast': icon_blast, 'venn': icon_venn, 'shield': icon_shield,
    'quake': icon_quake, 'tennis': icon_tennis,
}

# ---------------------------------------------------------------- stories
# (kicker, headline lines, deck, accent colour, icon)
LEAD = ("LEAD - SPAIN VOTES TODAY",
        ["SPAIN VOTES IN SNAP ELECTION",
         "FAR RIGHT EYES POWER"],
        "POLLS: PP 32%, PSOE 31%, VOX 17%. A PP-VOX WIN WOULD PUT THE FAR "
        "RIGHT IN GOVERNMENT FOR THE FIRST TIME SINCE FRANCO.",
        RED, 'ballot')

CARDS = [
    ("ASIA - TAIWAN",
     ["KMT WINS LOCAL POLLS",
      "NUCLEAR VOTE PASSES"],
     "KMT TAKES 11 OF 22 POSTS. VOTERS BACK NUCLEAR POWER, 62% YES.",
     TEAL, 'atom'),
    ("GULF - HORMUZ",
     ["ANOTHER TANKER BURNS",
      "AFTER MINE STRIKE"],
     "IRAN SAYS A TANKER HIT A MINE EAST OF THE STRAIT TODAY. ITS ARMY "
     "SAYS IT DOWNED A DRONE.",
     ORANGE, 'tanker'),
    ("ASIA - MYANMAR",
     ["60+ DEAD IN 3 DAYS",
      "OF AIR STRIKES"],
     "WEDDING IN MOE BYE HIT: 21 KILLED, 5 OF THEM CHILDREN. A SCHOOL "
     "AND A MARKET WERE HIT TOO.",
     PURPLE, 'blast'),
    ("MIDDLE EAST - ISRAEL",
     ["NETANYAHU OFFERS",
      "UNITY DEAL"],
     "PM WOULD LET RIVAL EISENKOT LEAD A UNITY GOVERNMENT FIRST. "
     "COALITION TALKS SET FOR TODAY.",
     SLATE, 'venn'),
    ("EUROPE - BRITAIN",
     ["BENEFITS SYSTEMS",
      "STILL OFFLINE"],
     "DWP CONFIRMS CYBERATTACK AFTER THURSDAY BREACH. PENSIONS AND "
     "BENEFIT PAYMENTS CONTINUE.",
     NAVY, 'shield'),
    ("AMERICAS - CALIFORNIA",
     ["QUAKE M5.0 SHAKES",
      "LOS ANGELES"],
     "TREMORS FELT ACROSS LA AFTER A QUAKE OFF MANHATTAN BEACH. NO "
     "MAJOR DAMAGE REPORTED.",
     TEAL, 'quake'),
]

BOTTOM = ("SPORT - DAVIS CUP",
          "SPAIN INTO DAVIS CUP FINAL",
          "ALCARAZ STARS AS SPAIN BEAT BRITAIN 2-0. THE FINAL IS TODAY.",
          RED, 'tennis')


# ---------------------------------------------------------------- page
def draw_card(cv, x, y, w, h, kicker, lines, deck, accent, icon):
    cv.fill_rect(x, y, w, h, WHITE)
    cv.rect(x, y, w, h, LIGHT, 2)
    cv.fill_rect(x, y, w, 6, accent)
    cv.text(x + 16, y + 18, kicker, 2, accent)
    yy = y + 44
    for ln in lines:
        cv.text(x + 16, yy, ln, 2, INK)
        yy += 18
    cv.para(x + 16, y + 92, deck, 2, GREY, w - 16 - 118, 17)
    ICONS[icon](cv, x + w - 108, y + 52, 92, accent)


def main():
    cv = Canvas(W, H, PAPER)

    # masthead
    cv.fill_rect(0, 0, W, 100, NAVY)
    title = "THE WORLD TODAY"
    cv.text((W - cv.text_w(title, 4)) // 2, 14, title, 4, WHITE)
    date = "SUNDAY - 29 NOVEMBER 2026"
    cv.text((W - cv.text_w(date, 3)) // 2, 56, date, 3, GOLD)
    cv.fill_rect(0, 100, W, 4, RED)

    # lead story
    lx, ly, lw, lh = 16, 112, 992, 144
    cv.fill_rect(lx, ly, lw, lh, WHITE)
    cv.rect(lx, ly, lw, lh, LIGHT, 2)
    cv.fill_rect(lx, ly, 12, lh, LEAD[3])
    kicker, lines, deck, accent, icon = LEAD
    cv.text(lx + 28, ly + 14, kicker, 2, accent)
    yy = ly + 38
    for ln in lines:
        cv.text(lx + 28, yy, ln, 3, INK)
        yy += 24
    cv.para(lx + 28, ly + 94, deck, 2, GREY, lw - 28 - 150, 17)
    ICONS[icon](cv, lx + lw - 148, ly + 22, 112, accent)

    # six cards: 2 columns x 3 rows
    cw, chh = 488, 178
    for i, (kicker, lines, deck, accent, icon) in enumerate(CARDS):
        cx = 16 + (i % 2) * (cw + 16)
        cy = 264 + (i // 2) * (chh + 8)
        draw_card(cv, cx, cy, cw, chh, kicker, lines, deck, accent, icon)

    # bottom wide card: Davis Cup
    bx, by, bw, bh = 16, 822, 992, 112
    cv.fill_rect(bx, by, bw, bh, WHITE)
    cv.rect(bx, by, bw, bh, LIGHT, 2)
    cv.fill_rect(bx, by, bw, 6, BOTTOM[3])
    kicker, headline, deck, accent, icon = BOTTOM
    ICONS[icon](cv, bx + 18, by + 18, 76, accent)
    cv.text(bx + 116, by + 14, kicker, 2, accent)
    cv.text(bx + 116, by + 38, headline, 3, INK)
    cv.text(bx + 116, by + 72, deck, 2, GREY)

    # footer
    cv.fill_rect(16, 946, 992, 2, LIGHT)
    f1 = "ALL 8 STORIES HAPPENED OR WERE FIRST REPORTED 29 NOVEMBER 2026"
    f2 = "SOURCES: REUTERS - AL JAZEERA - AFP - THE HINDU - INDIA TODAY"
    cv.text((W - cv.text_w(f1, 2)) // 2, 962, f1, 2, INK)
    cv.text((W - cv.text_w(f2, 2)) // 2, 988, f2, 2, GREY)

    # ---- PNG encode (filter 0, zlib level 9) ----
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += cv.buf[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(typ, data):
        out = struct.pack(">I", len(data)) + typ + data
        out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", comp) + chunk(b"IEND", b""))

    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not outdir:
        outdir = "/output" if os.path.isdir("/output") else "out"
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    with open(path, "wb") as f:
        f.write(png)
    print("wrote %s (%d bytes)" % (path, len(png)))


if __name__ == "__main__":
    main()
