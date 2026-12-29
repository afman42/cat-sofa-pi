#!/usr/bin/env python3
"""Wordless picture: smug orange tabby beside claw-shredded sofa. Stdlib only."""
import math, os, struct, zlib

W = 1024
S = 2                      # supersample factor
FW = W * S

FUR        = (232, 138, 54)
FUR_DARK   = (198, 102, 34)
FUR_STRIPE = (168, 78, 22)
CREAM      = (253, 236, 208)
CREAM_SH   = (231, 208, 172)
WHITE      = (255, 251, 242)
STUFF_SH   = (226, 212, 188)
TEAL       = (62, 142, 134)
TEAL_DARK  = (40, 102, 97)
TEAL_LIGHT = (96, 168, 158)
TEAL_IN    = (28, 74, 72)
WALL       = (245, 232, 208)
WALL_SH    = (228, 212, 184)
WOOD       = (181, 128, 80)
WOOD_DARK  = (138, 94, 56)
WOOD_LIGHT = (205, 154, 104)
RUG        = (206, 126, 74)
RUG_LIGHT  = (233, 205, 160)
RUG_DARK   = (172, 96, 54)
PINK       = (240, 160, 152)
NOSE       = (226, 128, 128)
AMBER      = (245, 190, 78)
INK        = (58, 40, 32)
SLASH      = (52, 34, 28)
FRAME      = (150, 102, 62)
SKY        = (198, 226, 236)
SKY_CLOUD  = (244, 250, 252)
BASEBOARD  = (226, 210, 182)


class Canvas:
    def __init__(self, bg):
        self.w = FW
        self.h = FW
        self.buf = bytearray(bytes(bg) * (FW * FW))

    def _span(self, y, x0, x1, col, a):
        if x0 < 0: x0 = 0
        if x1 > self.w - 1: x1 = self.w - 1
        if x1 < x0: return
        buf = self.buf
        i = (y * self.w + x0) * 3
        n = x1 - x0 + 1
        if a >= 255:
            buf[i:i + n * 3] = bytes(col) * n
            return
        r, g, b = col
        ia = 255 - a
        for k in range(i, i + n * 3, 3):
            buf[k]     = (buf[k] * ia + r * a) // 255
            buf[k + 1] = (buf[k + 1] * ia + g * a) // 255
            buf[k + 2] = (buf[k + 2] * ia + b * a) // 255

    def ellipse(self, cx, cy, rx, ry, col, a=255):
        cx *= S; cy *= S; rx *= S; ry *= S
        if rx <= 0 or ry <= 0: return
        y0 = max(0, int(math.ceil(cy - ry - 0.5)))
        y1 = min(self.h - 1, int(math.floor(cy + ry + 0.5)))
        for y in range(y0, y1 + 1):
            dy = (y + 0.5 - cy) / ry
            if dy <= -1 or dy >= 1: continue
            t = math.sqrt(1.0 - dy * dy)
            self._span(y, int(math.ceil(cx - rx * t - 0.5)), int(math.floor(cx + rx * t + 0.5)), col, a)

    def circle(self, cx, cy, r, col, a=255):
        self.ellipse(cx, cy, r, r, col, a)

    def poly(self, pts, col, a=255):
        p = [(x * S, y * S) for x, y in pts]
        ymin = min(q[1] for q in p)
        ymax = max(q[1] for q in p)
        y0 = max(0, int(math.ceil(ymin - 0.5)))
        y1 = min(self.h - 1, int(math.floor(ymax + 0.5)))
        n = len(p)
        for y in range(y0, y1 + 1):
            yc = y + 0.5
            xs = []
            for i in range(n):
                x0, yy0 = p[i]
                x1, yy1 = p[(i + 1) % n]
                if (yy0 <= yc < yy1) or (yy1 <= yc < yy0):
                    xs.append(x0 + (yc - yy0) * (x1 - x0) / (yy1 - yy0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self._span(y, int(math.ceil(xs[i] - 0.5)), int(math.floor(xs[i + 1] + 0.5)), col, a)

    def rrect(self, x0, y0, x1, y1, r, col, a=255):
        r = min(r, (x1 - x0) / 2, (y1 - y0) / 2)
        pts = []
        for cx, cy, start in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270)):
            for i in range(7):
                ang = math.radians(start + i * 15)
                pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
        self.poly(pts, col, a)

    def rect(self, x0, y0, x1, y1, col, a=255):
        self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, a)

    def thick(self, pts, w, col, a=255):
        """Polyline drawn with stamped circles."""
        r = w / 2.0
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
            dx, dy = xb - xa, yb - ya
            L = math.hypot(dx, dy)
            if L < 1e-6:
                self.circle(xa, ya, r, col, a)
                continue
            steps = max(1, int(L / max(1.2, r * 0.55)))
            for i in range(steps + 1):
                t = i / steps
                self.circle(xa + dx * t, ya + dy * t, r, col, a)

    def cloud(self, cx, cy, r, col=WHITE, a=255):
        for ox, oy, k in ((0, 0, 1.0), (-0.85, 0.22, 0.72), (0.85, 0.2, 0.68),
                          (-0.3, -0.68, 0.62), (0.32, -0.58, 0.56), (0.1, 0.5, 0.6)):
            self.circle(cx + ox * r, cy + oy * r, r * k, col, a)

    def stuff_puff(self, cx, cy, r, a=255):
        """Stuffing cloud with soft under-shadow."""
        self.cloud(cx + r * 0.08, cy + r * 0.14, r * 0.92, STUFF_SH, a)
        self.cloud(cx, cy, r * 0.84, WHITE, a)
        self.circle(cx - r * 0.28, cy - r * 0.2, r * 0.3, WHITE, a)


def downsample(cv):
    src = cv.buf
    sw = cv.w
    out = bytearray(W * W * 3)
    for y in range(W):
        r0 = (2 * y) * sw * 3
        r1 = r0 + sw * 3
        o = y * W * 3
        for x in range(W):
            a = r0 + x * 6
            b = r1 + x * 6
            out[o]     = (src[a] + src[a + 3] + src[b] + src[b + 3] + 2) >> 2
            out[o + 1] = (src[a + 1] + src[a + 4] + src[b + 1] + src[b + 4] + 2) >> 2
            out[o + 2] = (src[a + 2] + src[a + 5] + src[b + 2] + src[b + 5] + 2) >> 2
            o += 3
    return out


def write_png(path, rgb):
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    raw = bytearray()
    for y in range(W):
        raw.append(0)
        raw += rgb[y * W * 3:(y + 1) * W * 3]
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, W, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


# ----------------------------------------------------------------- scene ----

def draw_room(c):
    c.rect(0, 0, W, 690, WALL)
    # soft daylight wash from the window
    c.ellipse(690, 250, 340, 300, (255, 248, 232), 70)
    # floor
    c.rect(0, 690, W, W, WOOD)
    c.rect(0, 690, W, 708, BASEBOARD)
    c.rect(0, 708, W, 714, WOOD_DARK, 160)
    for i, y in enumerate((760, 820, 890, 965)):
        c.rect(0, y, W, y + 5, WOOD_DARK, 150)
        off = 60 if i % 2 == 0 else 200
        x = off
        while x < W:
            c.rect(x, y + 5, x + 5, (760, 820, 890, 965, W)[i + 1], WOOD_DARK, 110)
            x += 240
    c.rect(0, 712, W, 760, WOOD_LIGHT, 46)
    # window on wall above sofa
    c.rrect(612, 96, 782, 292, 10, FRAME)
    c.rrect(624, 108, 770, 280, 6, SKY)
    c.cloud(672, 168, 24, SKY_CLOUD)
    c.ellipse(732, 262, 46, 26, (186, 216, 182))
    c.rect(690, 108, 702, 280, FRAME)
    c.rect(624, 186, 770, 198, FRAME)
    c.rrect(606, 288, 788, 300, 5, WOOD_DARK)
    # round rug
    c.ellipse(410, 905, 372, 124, RUG_DARK, 90)
    c.ellipse(408, 898, 366, 118, RUG)
    c.ellipse(408, 898, 318, 100, RUG_LIGHT, 150)
    c.ellipse(408, 898, 264, 82, RUG)
    c.ellipse(408, 898, 180, 54, RUG_LIGHT, 130)
    c.ellipse(408, 898, 120, 34, RUG)


def draw_scratching_post(c):
    # pristine sisal post in the corner: the joke is it was right there
    c.ellipse(92, 866, 52, 16, WOOD_DARK, 110)
    c.ellipse(90, 860, 50, 15, WOOD)
    c.rrect(72, 658, 110, 862, 10, (222, 196, 152))
    for y in range(672, 858, 18):
        c.rrect(72, y, 110, y + 8, 4, (190, 156, 112), 220)
    c.ellipse(91, 656, 48, 15, WOOD_DARK)
    c.ellipse(91, 650, 46, 14, WOOD_LIGHT)
    c.circle(91, 642, 8, TEAL_LIGHT)  # untouched toy ball on top


def slashes(c, x0, y0, x1, y1, n, spread, w=6, edge=True):
    """Parallel claw slashes between two guide points."""
    for i in range(n):
        t = i - (n - 1) / 2.0
        ox = t * spread
        pts = [(x0 + ox, y0 + abs(t) * 6), (x0 + (x1 - x0) * 0.5 + ox * 1.15, (y0 + y1) / 2 + abs(t) * 4),
               (x1 + ox * 1.3, y1 + abs(t) * 8)]
        if edge:
            c.thick([(x, y + 2) for x, y in pts], w * 0.9, TEAL_LIGHT, 200)
        c.thick(pts, w, SLASH)


def draw_sofa(c):
    # ground shadow
    c.ellipse(760, 812, 290, 26, INK, 46)
    # legs
    for lx in (512, 640, 900, 986):
        c.rrect(lx, 790, lx + 34, 852, 8, WOOD_DARK)
        c.rrect(lx + 4, 790, lx + 30, 846, 6, WOOD)
    # base
    c.rrect(486, 630, 1018, 806, 34, TEAL_DARK)
    # backrest
    c.rrect(500, 420, 1010, 700, 58, TEAL)
    c.rrect(520, 432, 990, 470, 24, TEAL_LIGHT, 90)
    # back cushions
    c.rrect(512, 446, 752, 668, 44, TEAL_LIGHT)
    c.rrect(512, 446, 752, 468, 22, (128, 190, 178), 120)
    c.rrect(760, 446, 996, 668, 44, TEAL_LIGHT)
    c.rrect(760, 446, 996, 468, 22, (128, 190, 178), 120)
    c.rrect(756, 470, 762, 660, 3, TEAL_DARK, 140)
    # seat cushions
    c.rrect(560, 636, 786, 706, 30, (112, 182, 170))
    c.rrect(798, 636, 996, 706, 30, (112, 182, 170))
    c.rrect(566, 640, 780, 656, 14, (150, 208, 196), 150)
    c.rrect(804, 640, 990, 656, 14, (150, 208, 196), 150)
    # right armrest (intact)
    c.rrect(982, 596, 1030, 764, 26, TEAL)
    c.rrect(1000, 588, 1032, 760, 20, TEAL_LIGHT, 90)
    c.ellipse(1002, 618, 26, 30, TEAL)
    # ---- left armrest: shredded ----
    c.rrect(482, 590, 568, 766, 28, TEAL)
    c.ellipse(524, 612, 44, 30, TEAL_LIGHT)
    c.ellipse(520, 620, 30, 18, TEAL_LIGHT, 160)
    # claw slashes over left back cushion + armrest + seat (darker, wider)
    slashes(c, 536, 500, 512, 640, 5, 26, 8)
    slashes(c, 548, 520, 530, 630, 4, 16, 5, edge=False)
    slashes(c, 502, 628, 490, 748, 4, 18, 8)
    slashes(c, 566, 650, 588, 700, 4, 14, 7)
    # torn gash (dark interior) on armrest front and cushion corner
    c.ellipse(520, 676, 30, 48, TEAL_IN)
    c.poly([(496, 640), (520, 652), (538, 640), (532, 700), (504, 716)], TEAL_IN)
    c.ellipse(566, 500, 16, 40, TEAL_IN)
    # curled fabric flaps peeling outward
    c.poly([(544, 640), (590, 624), (600, 660), (556, 676)], TEAL_LIGHT)
    c.poly([(556, 660), (596, 668), (588, 700), (552, 694)], TEAL)
    c.poly([(478, 656), (450, 668), (452, 706), (486, 700)], TEAL_LIGHT)
    c.poly([(486, 700), (452, 712), (462, 742), (494, 730)], TEAL_DARK)
    c.thick([(556, 648), (588, 640), (600, 660)], 3, TEAL_DARK, 200)
    c.thick([(482, 668), (456, 678)], 3, TEAL_DARK, 200)
    # stuffing bursting out (burst enlarged)
    c.stuff_puff(556, 616, 66)
    c.stuff_puff(608, 570, 52)
    c.stuff_puff(656, 622, 42)
    c.stuff_puff(640, 556, 30)
    c.stuff_puff(548, 706, 56)
    c.stuff_puff(498, 730, 46)
    c.stuff_puff(600, 690, 36)
    c.stuff_puff(682, 586, 26)
    c.stuff_puff(470, 640, 28)
    c.stuff_puff(626, 654, 28)
    # loose threads hanging from gash
    c.thick([(530, 742), (520, 790), (534, 826), (518, 862)], 3, CREAM, 220)
    c.thick([(496, 738), (478, 780), (488, 812)], 3, TEAL_LIGHT, 230)
    c.thick([(566, 706), (574, 750), (560, 786)], 3, CREAM, 200)
    c.thick([(604, 678), (614, 716)], 3, TEAL_LIGHT, 200)


def draw_floor_debris(c):
    # sofa cushion fallen on floor, leaking stuffing
    c.ellipse(700, 906, 104, 26, INK, 40)
    c.ellipse(694, 884, 104, 46, TEAL_DARK)
    c.ellipse(690, 878, 100, 42, TEAL_LIGHT)
    c.ellipse(690, 870, 88, 28, (128, 190, 178), 140)
    c.ellipse(620, 882, 26, 34, TEAL_IN)
    c.poly([(606, 862), (640, 846), (654, 878), (618, 896)], TEAL_LIGHT)
    c.stuff_puff(604, 874, 34)
    c.stuff_puff(578, 896, 24)
    c.stuff_puff(640, 840, 18)
    # stuffing tufts across rug and floor
    for x, y, r in ((524, 892, 17), (466, 922, 14), (556, 936, 13), (612, 950, 15),
                    (438, 856, 11), (748, 944, 12), (392, 930, 10), (826, 890, 12), (860, 858, 9)):
        c.stuff_puff(x, y, r)
    # trail of stuffing-dust pawprints from shredded armrest to the cat
    for x, y, r in ((498, 846, 12), (468, 862, 11), (438, 878, 11), (410, 892, 10)):
        c.ellipse(x, y, r, r * 0.72, WHITE, 200)
        for ox, oy in ((-0.7, -0.9), (0, -1.2), (0.7, -0.9)):
            c.circle(x + ox * r, y + oy * r, r * 0.34, WHITE, 200)


def draw_cat(c):
    # shadow on rug
    c.ellipse(320, 944, 190, 28, INK, 70)

    # ---- tail curled around front paws (behind paw tips, over body base) ----
    tail = [(186, 828), (156, 880), (176, 926), (250, 950), (350, 954), (430, 936), (462, 906)]
    for i, ((xa, ya), (xb, yb)) in enumerate(zip(tail, tail[1:])):
        r = 22 - i * 1.3
        steps = 14
        for s in range(steps + 1):
            t = s / steps
            c.circle(xa + (xb - xa) * t, ya + (yb - ya) * t, r, FUR if i % 2 == 0 else FUR)
    # tail ring stripes
    for x, y, w in ((168, 908, 30), (208, 938, 30), (272, 948, 30), (338, 950, 28), (400, 940, 26), (444, 920, 24)):
        c.thick([(x - 8, y - 14), (x + 8, y + 14)], 9, FUR_STRIPE, 200)
    c.circle(462, 904, 16, CREAM)  # tail tip fluff

    # ---- body ----
    c.ellipse(300, 762, 156, 180, FUR)
    c.ellipse(250, 730, 96, 132, FUR, 255)
    # haunch shading
    c.ellipse(202, 812, 70, 108, FUR_DARK, 70)
    c.ellipse(392, 800, 62, 104, FUR_DARK, 60)
    # flank stripes
    for i, y in enumerate((700, 748, 796, 844)):
        c.thick([(158 - i * 2, y), (190, y + 16)], 13, FUR_STRIPE, 210)
        c.thick([(444 + i * 2, y), (410, y + 16)], 13, FUR_STRIPE, 210)
    c.thick([(196, 676), (232, 690)], 12, FUR_STRIPE, 190)
    c.thick([(404, 676), (368, 690)], 12, FUR_STRIPE, 190)
    # cream chest, puffed
    c.ellipse(300, 694, 84, 104, CREAM)
    for x, y, r in ((244, 760, 26), (272, 782, 24), (300, 790, 26), (330, 782, 24), (360, 756, 26)):
        c.circle(x, y, r, CREAM)
    c.circle(246, 780, 16, CREAM_SH, 120)
    # ---- front legs ----
    c.rrect(238, 764, 294, 922, 26, FUR)
    c.rrect(304, 764, 360, 890, 26, FUR)
    c.rrect(244, 800, 262, 908, 9, FUR_DARK, 60)
    # paws together
    c.ellipse(262, 918, 34, 22, FUR)
    c.ellipse(262, 920, 32, 20, CREAM)
    c.thick([(250, 908), (250, 930)], 3, FUR_DARK, 150)
    c.thick([(272, 908), (272, 930)], 3, FUR_DARK, 150)
    # raised right paw, holding the evidence
    c.ellipse(336, 886, 34, 24, FUR)
    c.ellipse(336, 888, 30, 20, CREAM)
    c.thick([(326, 878), (326, 898)], 3, FUR_DARK, 150)
    c.thick([(346, 878), (346, 898)], 3, FUR_DARK, 150)
    # stuffing tuft clutched in paw
    c.stuff_puff(354, 856, 30)
    c.stuff_puff(378, 840, 18)
    c.stuff_puff(330, 838, 14)
    # ---- loose thread from ripped sofa curling to the guilty paw ----
    c.thick([(498, 812), (462, 856), (418, 876), (372, 868)], 3, CREAM, 230)

    # ---- ears ----
    c.poly([(190, 512), (180, 404), (270, 462)], FUR)
    c.poly([(336, 462), (420, 400), (414, 512)], FUR)
    c.poly([(206, 498), (200, 434), (254, 470)], PINK)
    c.poly([(350, 468), (400, 430), (398, 498)], PINK)
    # ear tufts
    c.thick([(184, 410), (176, 386)], 6, FUR, 220)
    c.thick([(418, 404), (428, 380)], 6, FUR, 220)

    # ---- head ----
    c.ellipse(300, 564, 132, 114, FUR)
    c.circle(188, 590, 30, FUR)
    c.circle(412, 590, 30, FUR)
    # forehead tabby M
    for x, tilt in ((268, -4), (300, 0), (332, 4)):
        c.thick([(x, 462), (x + tilt, 506)], 11, FUR_STRIPE, 230)
    # cheek stripes
    for i, y in enumerate((562, 588)):
        c.thick([(170 + i * 6, y), (208, y + 6)], 9, FUR_STRIPE, 200)
        c.thick([(430 - i * 6, y), (392, y + 6)], 9, FUR_STRIPE, 200)
    # muzzle
    c.ellipse(280, 606, 36, 29, CREAM)
    c.ellipse(320, 606, 36, 29, CREAM)
    c.ellipse(300, 634, 28, 20, CREAM)
    # blush
    c.ellipse(212, 604, 24, 14, PINK, 110)
    c.ellipse(388, 604, 24, 14, PINK, 110)
    # ---- smug half-closed eyes, looking pointedly AWAY (right, off the damage) ----
    for ex, ey in ((252, 552), (348, 548)):
        c.ellipse(ex, ey + 4, 30, 22, AMBER)          # visible lower sliver
        c.ellipse(ex + 8, ey + 6, 9, 14, INK)         # slit pupil glancing away
        c.circle(ex + 12, ey + 2, 4, WHITE, 220)      # glint
        c.ellipse(ex, ey - 18, 34, 26, FUR)           # heavy relaxed upper lid
        c.thick([(ex - 30, ey - 4), (ex, ey + 3), (ex + 30, ey - 4)], 6, INK, 240)
        c.thick([(ex - 32, ey - 6), (ex - 38, ey - 12)], 4, INK, 200)
        c.thick([(ex + 32, ey - 6), (ex + 38, ey - 12)], 4, INK, 200)
        c.thick([(ex - 24, ey + 12), (ex, ey + 16), (ex + 24, ey + 12)], 3, FUR_DARK, 150)
    # brows
    c.thick([(222, 512), (252, 500), (282, 512)], 6, FUR_STRIPE, 140)
    c.thick([(318, 510), (348, 498), (378, 510)], 6, FUR_STRIPE, 140)
    # nose + tiny satisfied smile
    c.poly([(286, 584), (314, 584), (300, 600)], NOSE)
    c.ellipse(300, 588, 12, 5, WHITE, 90)
    c.thick([(300, 600), (300, 614)], 4, INK, 220)
    c.thick([(300, 614), (288, 622), (276, 620), (268, 612)], 5, INK, 230)
    c.thick([(300, 614), (312, 622), (324, 620), (332, 612)], 5, INK, 230)
    # whiskers, fanned
    for sx in (1, -1):
        bx = 300 + sx * 36
        for ey, ty in ((0, 600), (8, 628), (16, 656)):
            c.thick([(bx, 610 + ey * 0.25), (bx + sx * 92, ty)], 3, WHITE, 235)
    # stuffing bits stuck on head and whiskers
    c.stuff_puff(408, 432, 16)
    c.stuff_puff(214, 470, 10)
    c.stuff_puff(436, 638, 9)
    c.stuff_puff(266, 468, 8)
    c.stuff_puff(302, 452, 7)


def render():
    c = Canvas(WALL)
    draw_room(c)
    draw_scratching_post(c)
    draw_sofa(c)
    draw_floor_debris(c)
    draw_cat(c)
    rgb = downsample(c)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, "entry.png")
        fh = open(path, "wb")
        fh.close()
    except OSError:
        out_dir = os.path.join(os.getcwd(), "output")
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, "entry.png")
    write_png(path, rgb)
    return path


if __name__ == "__main__":
    p = render()
    print("wrote %s (%d bytes)" % (p, os.path.getsize(p)))
