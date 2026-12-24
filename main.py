#!/usr/bin/env python3
"""Draw Your AI's Shopfront — "The Steaming Kettle" Teahouse No. 7.

A deterministic, pure-stdlib program (no network, no model calls, no
third-party packages: the grader runs python:3.13-slim, which ships no
Pillow and no fonts). It draws one 600x800 portrait PNG of a shopfront
and writes it to /output/entry.png.

The shop: a teahouse whose building IS a giant teapot — round glazed
body, copper lid for a roof, a spout on the left, a brass handle on the
right, steam curling from the spout. The name is on a big cream sign
across the pot's shoulder and the number 7 is in a brass-ringed plaque
on the door. Nothing is a real brand; nothing is a real person.
"""

import os
import struct
import sys
import zlib

W, H = 600, 800

# ---------------------------------------------------------------- palette
SKY_TOP = (23, 58, 92)
SKY_MID = (64, 116, 141)
SKY_LOW = (244, 166, 90)
SUN = (255, 209, 102)
SUN_CORE = (255, 236, 170)
CLOUD = (255, 244, 224)
ROOF_DIST = (38, 70, 80)
PAVE = (141, 133, 120)
PAVE_DARK = (110, 103, 92)
PAVE_LINE = (94, 88, 78)
POT = (14, 124, 123)
POT_DARK = (9, 88, 90)
POT_LIGHT = (23, 163, 152)
POT_SHEEN = (64, 199, 186)
COPPER = (192, 86, 33)
COPPER_DARK = (146, 60, 22)
GOLD = (217, 164, 65)
GOLD_DARK = (178, 124, 38)
CREAM = (255, 243, 220)
CREAM_DARK = (238, 220, 188)
TEAL_INK = (15, 76, 92)
AMBER = (255, 201, 120)
AMBER_DEEP = (255, 158, 79)
WOOD = (93, 58, 26)
WOOD_DARK = (66, 40, 17)
BRASS = (212, 160, 60)
LEAF = (46, 125, 50)
LEAF_DARK = (30, 90, 36)
TERRA = (180, 85, 45)
WHITE = (255, 255, 255)
SHADOW = (20, 30, 40)

OUT_DIR = (os.environ.get("OUTPUT_DIR")
           or os.environ.get("MAKEFUN_OUTPUT_DIR")
           or "/output")


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.buf = bytearray(w * h * 3)

    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i], self.buf[i + 1], self.buf[i + 2] = c

    def blend(self, x, y, c, a):
        """Blend colour c with alpha a (0..255) over the pixel."""
        if 0 <= x < self.w and 0 <= y < self.h and a > 0:
            i = (y * self.w + x) * 3
            inv = 255 - a
            self.buf[i] = (c[0] * a + self.buf[i] * inv) // 255
            self.buf[i + 1] = (c[1] * a + self.buf[i + 1] * inv) // 255
            self.buf[i + 2] = (c[2] * a + self.buf[i + 2] * inv) // 255

    def rect(self, x0, y0, x1, y1, c):
        x0, y0 = max(0, x0), max(0, y0)
        x1, y1 = min(self.w - 1, x1), min(self.h - 1, y1)
        for y in range(y0, y1 + 1):
            i = (y * self.w + x0) * 3
            for x in range(x0, x1 + 1):
                self.buf[i], self.buf[i + 1], self.buf[i + 2] = c
                i += 3

    def vgrad(self, x0, y0, x1, y1, top, bot):
        """Vertical gradient with a tiny deterministic dither (no banding)."""
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            t = (y - y0) / max(1, y1 - y0)
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                d = ((x * 7 + y * 13) % 5) - 2
                c = tuple(
                    max(0, min(255, int(top[k] + (bot[k] - top[k]) * t) + d))
                    for k in range(3)
                )
                self.px(x, y, c)

    def hline(self, x0, x1, y, c):
        for x in range(max(0, x0), min(self.w - 1, x1) + 1):
            self.px(x, y, c)

    def circle(self, cx, cy, r, c):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.hline(cx - dx, cx + dx, cy + dy, c)

    def circle_blend(self, cx, cy, r, c, a):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            for x in range(cx - dx, cx + dx + 1):
                self.blend(x, cy + dy, c, a)

    def ellipse(self, cx, cy, rx, ry, c):
        for dy in range(-ry, ry + 1):
            t = 1.0 - (dy * dy) / float(ry * ry)
            dx = int(rx * (t ** 0.5)) if t > 0 else 0
            self.hline(cx - dx, cx + dx, cy + dy, c)

    def ellipse_blend(self, cx, cy, rx, ry, c, a):
        for dy in range(-ry, ry + 1):
            t = 1.0 - (dy * dy) / float(ry * ry)
            dx = int(rx * (t ** 0.5)) if t > 0 else 0
            for x in range(cx - dx, cx + dx + 1):
                self.blend(x, cy + dy, c, a)

    def disc(self, cx, cy, r, c):
        self.circle(cx, cy, r, c)

    def poly(self, pts, c):
        """Scanline fill of a simple polygon."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h - 1, max(ys)) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.hline(int(xs[i]), int(xs[i + 1]), y, c)

    def thick_line(self, x0, y0, x1, y1, w, c):
        """A line drawn as a chain of discs (round caps and joins)."""
        import math

        dist = math.hypot(x1 - x0, y1 - y0)
        steps = max(1, int(dist / max(1, w // 3)))
        r = w // 2
        for i in range(steps + 1):
            t = i / steps
            self.circle(int(x0 + (x1 - x0) * t), int(y0 + (y1 - y0) * t), r, c)

    def thick_polyline(self, pts, widths, c):
        for i in range(len(pts) - 1):
            w = widths[min(i, len(widths) - 1)]
            self.thick_line(pts[i][0], pts[i][1], pts[i + 1][0],
                            pts[i + 1][1], w, c)

    def rrect(self, x0, y0, x1, y1, r, c):
        self.rect(x0 + r, y0, x1 - r, y1, c)
        self.rect(x0, y0 + r, x1, y1 - r, c)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                       (x0 + r, y1 - r), (x1 - r, y1 - r)):
            self.circle(cx, cy, r, c)

    def arc_dots(self, cx, cy, rx, ry, a0, a1, th, c, step=0.02):
        """Thick elliptical arc from angle a0 to a1 (radians)."""
        import math

        a = a0
        while a <= a1:
            x = int(cx + rx * math.cos(a))
            y = int(cy + ry * math.sin(a))
            self.circle(x, y, th // 2, c)
            a += step


# ---------------------------------------------------------------- 5x7 font
# Glyphs authored for this entry: 7 rows of 5 columns, '#' = ink.
FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", "..#..", ".#...", ".#..."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    "-": (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    "'": ("..#..", "..#..", "..#..", ".....", ".....", ".....", "....."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "&": (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    "*": (".....", "#.#.#", ".###.", "#####", ".###.", "#.#.#", "....."),
    "/": ("....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
}


def text_w(s, scale, tracking=1):
    return len(s) * (5 * scale + tracking) - tracking


def draw_text(cv, x, y, s, c, text, tracking=1):
    """Draw text at top-left (x, y); scale s = pixel size of one cell."""
    cx = x
    for ch in text:
        g = FONT.get(ch.upper(), FONT[" "])
        for r in range(7):
            row = g[r]
            for col in range(5):
                if row[col] == "#":
                    cv.rect(cx + col * s, y + r * s,
                            cx + col * s + s - 1, y + r * s + s - 1, c)
        cx += 5 * s + tracking


def draw_text_centred(cv, cx, y, s, c, text, tracking=1):
    draw_text(cv, cx - text_w(text, s, tracking) // 2, y, s, c, text, tracking)


# ---------------------------------------------------------------- PNG writer
def write_png(cv, path):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.buf[y * cv.w * 3:(y + 1) * cv.w * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(typ, data):
        out = struct.pack(">I", len(data)) + typ + data
        return out + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    os.chmod(path, 0o644)
    return len(png)


# ---------------------------------------------------------------- scene
def draw_scene(cv):
    import math

    # --- sky: dusk gradient (two stops, no seam) + sun + clouds + birds
    cv.vgrad(0, 0, W - 1, 280, SKY_TOP, SKY_MID)
    cv.vgrad(0, 280, W - 1, 648, SKY_MID, SKY_LOW)
    for r, a in ((90, 26), (70, 40), (52, 70)):
        cv.circle_blend(470, 108, r, SUN, a)
    cv.circle(470, 108, 42, SUN)
    cv.circle(470, 108, 34, SUN_CORE)
    for cx, cy, rx in ((110, 82, 46), (250, 58, 38), (150, 130, 30)):
        cv.ellipse_blend(cx, cy, rx, 13, CLOUD, 170)
        cv.ellipse_blend(cx + 18, cy + 5, rx - 16, 10, CLOUD, 170)
        cv.ellipse_blend(cx - 16, cy + 6, rx - 20, 9, CLOUD, 150)
    for bx, by in ((392, 186), (420, 168)):
        cv.thick_line(bx - 8, by + 4, bx, by, 3, (40, 60, 75))
        cv.thick_line(bx, by, bx + 8, by + 4, 3, (40, 60, 75))

    # --- distant rooftops, low at the edges behind the pot
    for x0, wdt, ht in ((0, 78, 34), (522, 78, 42)):
        cv.rect(x0, 648 - ht, x0 + wdt, 648, ROOF_DIST)
        cv.poly([(x0 - 4, 648 - ht), (x0 + wdt // 2, 648 - ht - 18),
                 (x0 + wdt + 4, 648 - ht)], ROOF_DIST)
        cv.rect(x0 + wdt - 16, 648 - ht - 26, x0 + wdt - 8, 648 - ht, ROOF_DIST)
    for wx, wy in ((28, 632), (52, 620), (548, 628), (572, 614)):
        cv.rect(wx, wy, wx + 6, wy + 8, AMBER)

    # --- pavement
    cv.rect(0, 648, W - 1, H - 1, PAVE)
    for y in (700, 752):
        cv.hline(0, W - 1, y, PAVE_LINE)
        cv.hline(0, W - 1, y + 1, PAVE_DARK)
    for x in range(0, W, 100):
        cv.rect(x + (0 if (x // 100) % 2 == 0 else 50), 700, x + (0 if (x // 100) % 2 == 0 else 50), 752, PAVE_LINE)
    for x in range(50, W, 100):
        cv.rect(x, 648, x, 700, PAVE_LINE)
        cv.rect(x + 50, 752, x + 50, H - 1, PAVE_LINE)
    # soft shadow under the pot
    cv.ellipse_blend(300, 672, 225, 16, SHADOW, 70)

    # --- teapot body: big glazed ellipse, shading, sheen
    cv.ellipse(300, 505, 215, 170, POT)
    cv.ellipse(300, 505, 215, 170, POT)  # solid body
    # right-side shade
    cv.ellipse_blend(430, 505, 120, 165, POT_DARK, 90)
    cv.ellipse_blend(452, 505, 70, 150, POT_DARK, 110)
    # left sheen
    cv.ellipse_blend(180, 480, 46, 130, POT_SHEEN, 70)
    cv.ellipse_blend(160, 470, 18, 100, POT_LIGHT, 90)
    # decorative gold rings around the lower belly
    cv.arc_dots(300, 560, 196, 82, 0.15, math.pi - 0.15, 6, GOLD)
    cv.arc_dots(300, 560, 196, 64, 0.25, math.pi - 0.25, 5, GOLD_DARK)
    # foot plinth
    cv.rrect(132, 640, 468, 676, 10, POT_DARK)
    cv.rrect(132, 640, 468, 652, 10, GOLD_DARK)

    # --- spout (left): tapered, rising, with a dark mouth
    cv.thick_polyline([(128, 486), (96, 440), (70, 388), (56, 338)],
                      [52, 44, 36, 28], POT)
    cv.thick_polyline([(128, 486), (96, 440), (70, 388), (56, 338)],
                      [52, 44, 36, 28], POT)
    cv.ellipse(56, 334, 15, 10, POT_DARK)
    cv.ellipse(56, 332, 10, 6, (8, 40, 42))
    # steam curls from the spout tip
    steam = [(52, 306, 16, 120), (38, 276, 20, 100), (52, 244, 24, 80),
             (34, 212, 26, 60), (52, 182, 22, 45)]
    for sx, sy, sr, sa in steam:
        cv.circle_blend(sx, sy, sr, WHITE, sa)
        cv.circle_blend(sx + 6, sy + 4, sr - 6, WHITE, sa // 2)

    # --- handle (right): brass C, both ends touching the body
    cv.thick_polyline([(480, 412), (540, 428), (566, 472), (542, 516),
                       (504, 532)], [26, 26, 26, 26, 26], GOLD_DARK)
    cv.thick_polyline([(480, 412), (540, 428), (566, 472), (542, 516),
                       (504, 532)], [18, 18, 18, 18, 18], GOLD)
    cv.circle(482, 413, 11, GOLD_DARK)
    cv.circle(503, 531, 11, GOLD_DARK)

    # --- lid roof: taller copper dome + gold rim + knob
    cv.ellipse(300, 318, 168, 86, COPPER)
    cv.ellipse_blend(300, 306, 168, 72, (214, 110, 55), 120)
    cv.ellipse_blend(230, 280, 60, 30, (232, 132, 78), 110)
    cv.arc_dots(300, 318, 168, 86, 0.08, math.pi - 0.08, 7, GOLD_DARK)
    cv.rect(291, 216, 309, 240, GOLD_DARK)
    cv.circle(300, 200, 22, GOLD)
    cv.circle(292, 192, 9, (255, 226, 150))
    # a wisp of steam from the lid knob
    for sx, sy, sr, sa in ((300, 168, 10, 90), (308, 146, 13, 70),
                           (296, 124, 15, 50)):
        cv.circle_blend(sx, sy, sr, WHITE, sa)

    # --- porthole windows: amber glow, dark rims, cross bars
    for wx in (185, 415):
        cv.circle(wx, 520, 50, TEAL_INK)
        cv.circle(wx, 520, 44, AMBER)
        cv.circle(wx, 520, 37, AMBER_DEEP)
        cv.circle_blend(wx - 13, 507, 13, (255, 236, 190), 130)
        cv.rect(wx - 4, 476, wx + 4, 564, TEAL_INK)
        cv.rect(wx - 40, 516, wx + 40, 524, TEAL_INK)
        # tiny tea-leaf sprig in the glass
        cv.ellipse(wx - 12, 546, 10, 5, LEAF_DARK)
        cv.ellipse(wx + 10, 548, 10, 5, LEAF)
        cv.thick_line(wx - 16, 552, wx + 16, 542, 3, LEAF_DARK)

    # --- sign board across the pot's shoulder: nested borders, cream face
    cv.rrect(100, 368, 500, 478, 12, TEAL_INK)
    cv.rrect(105, 373, 495, 473, 10, GOLD)
    cv.rrect(109, 377, 491, 469, 8, CREAM)
    draw_text_centred(cv, 300, 384, 3, TEAL_INK, "THE STEAMING", tracking=2)
    draw_text_centred(cv, 300, 410, 6, TEAL_INK, "KETTLE", tracking=3)
    draw_text_centred(cv, 300, 452, 2, COPPER_DARK, "* TEAHOUSE *", tracking=2)

    # --- arched door + number plaque
    cv.rect(262, 540, 338, 668, WOOD)
    cv.circle(300, 540, 38, WOOD)
    cv.rect(268, 546, 332, 662, WOOD_DARK)
    cv.circle(300, 546, 32, WOOD_DARK)
    cv.rect(274, 552, 326, 656, WOOD)
    cv.circle(300, 552, 26, WOOD)
    for lx in (286, 300, 314):
        cv.rect(lx, 556, lx, 652, WOOD_DARK)
    # fanlight: little amber arch at the top of the door
    cv.circle(300, 556, 16, AMBER)
    cv.rect(286, 556, 314, 560, AMBER)
    cv.rect(298, 542, 302, 572, WOOD_DARK)
    # brass knob
    cv.circle(326, 612, 6, BRASS)
    cv.circle(324, 610, 2, (255, 236, 170))
    # number plaque: cream disc, gold ring, big teal 7
    cv.circle(300, 612, 30, GOLD)
    cv.circle(300, 612, 25, CREAM)
    draw_text_centred(cv, 300, 592, 6, TEAL_INK, "7")
    # stone step
    cv.rrect(242, 668, 358, 684, 6, (196, 188, 172))
    cv.rrect(242, 668, 358, 674, 6, (220, 212, 196))

    # --- doormat
    cv.rrect(248, 690, 352, 712, 6, (122, 59, 46))
    cv.rrect(254, 695, 346, 707, 4, (146, 78, 60))

    # --- potted tea plants flanking the door
    for px in (168, 432):
        cv.ellipse(px, 622, 34, 26, LEAF)
        cv.ellipse(px - 14, 632, 22, 18, LEAF_DARK)
        cv.ellipse(px + 14, 632, 22, 18, LEAF)
        cv.poly([(px - 24, 648), (px + 24, 648), (px + 18, 690),
                 (px - 18, 690)], TERRA)
        cv.rect(px - 26, 644, px + 26, 652, (140, 60, 30))

    # --- hanging lantern by the door (clear of the right window)
    cv.thick_line(338, 545, 354, 545, 4, TEAL_INK)
    cv.thick_line(354, 545, 354, 558, 3, TEAL_INK)
    cv.rect(344, 558, 366, 592, GOLD_DARK)
    cv.rect(348, 562, 362, 588, AMBER)
    cv.circle_blend(355, 575, 24, AMBER, 60)
    cv.rect(348, 558, 362, 564, TEAL_INK)

    # --- A-frame chalkboard on the pavement
    cv.poly([(44, 742), (60, 656), (72, 656), (60, 742)], WOOD_DARK)
    cv.poly([(128, 742), (112, 656), (100, 656), (112, 742)], WOOD_DARK)
    cv.poly([(52, 662), (120, 662), (116, 736), (56, 736)], (34, 44, 52))
    cv.rect(52, 662, 120, 668, WOOD)
    draw_text_centred(cv, 86, 678, 2, CREAM, "FRESH", tracking=1)
    draw_text_centred(cv, 86, 696, 2, CREAM, "BREW", tracking=1)
    draw_text_centred(cv, 86, 716, 1, GOLD, "ALL DAY", tracking=1)


def main():
    cv = Canvas(W, H)
    draw_scene(cv)
    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, "entry.png")
    size = write_png(cv, path)
    print("wrote %s (%dx%d, %d bytes)" % (path, W, H, size))


if __name__ == "__main__":
    sys.exit(main())
