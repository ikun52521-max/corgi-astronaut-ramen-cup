#!/usr/bin/env python3
"""Corgi Astronaut Slurping Ramen in Zero Gravity (stdlib only).

The grader image has no Pillow, so this draws the 1024x1024 picture
into a raw RGB buffer with hand-rolled primitives and encodes the PNG
with zlib/struct. A cheerful corgi in a tiny astronaut suit floats
beside a round station window over Earth, slurping instant ramen with
chopsticks while noodles, an egg and fish cakes drift away.
Writes /output/entry.png (MAKEFUN_OUTPUT_DIR overrides for local runs).
"""
import math
import os
import random
import struct
import zlib

S = 1024
rng = random.Random(20261223)
buf = bytearray(S * S * 3)


def px(x, y, c):
    if 0 <= x < S and 0 <= y < S:
        i = (y * S + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = c


def rect(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(S, y1)):
        base = y * S * 3
        for x in range(max(0, x0), min(S, x1)):
            i = base + x * 3
            buf[i], buf[i + 1], buf[i + 2] = c


def ellipse(cx, cy, rx, ry, c):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        w = rx * math.sqrt(1 - t * t)
        rect(int(cx - w), y, int(cx + w) + 1, y + 1, c)


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def ring(cx, cy, r, w, c, a0=0, a1=360):
    steps = max(24, int(r * 6))
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        circle(int(cx + r * math.cos(a)), int(cy + r * math.sin(a)), w, c)


def line(x0, y0, x1, y1, w, c):
    n = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2))
    for i in range(n + 1):
        circle(int(x0 + (x1 - x0) * i / n), int(y0 + (y1 - y0) * i / n), w, c)


def poly(pts, c):
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
            if (ay <= y < by) or (by <= y < ay):
                xs.append(ax + (y - ay) * (bx - ax) / (by - ay))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            rect(int(xs[i]), y, int(xs[i + 1]) + 1, y + 1, c)


FONT = {
    "R": ["1110", "1001", "1001", "1110", "1010", "1001", "1001"],
    "A": ["0110", "1001", "1001", "1111", "1001", "1001", "1001"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "E": ["1111", "1000", "1000", "1110", "1000", "1000", "1111"],
    "N": ["1001", "1101", "1011", "1001", "1001", "1001", "1001"],
    "Z": ["1111", "0001", "0010", "0100", "1000", "1000", "1111"],
    "O": ["0110", "1001", "1001", "1001", "1001", "1001", "0110"],
    "G": ["0111", "1000", "1000", "1011", "1001", "1001", "0111"],
    "B": ["1110", "1001", "1001", "1110", "1001", "1001", "1110"],
    "K": ["1001", "1010", "1100", "1000", "1100", "1010", "1001"],
    "9": ["0110", "1001", "1001", "0111", "0001", "0010", "0110"],
    "-": ["0000", "0000", "0000", "1111", "0000", "0000", "0000"],
    " ": ["000", "000", "000", "000", "000", "000", "000"],
}


def text(cx, cy, s, scale, c):
    w = sum(len(FONT[ch][0]) + 1 for ch in s) - 1
    x = int(cx - w * scale / 2)
    y = int(cy - 7 * scale / 2)
    for ch in s:
        glyph = FONT[ch]
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == "1":
                    rect(x + gx * scale, y + gy * scale,
                         x + (gx + 1) * scale, y + (gy + 1) * scale, c)
        x += (len(glyph[0]) + 1) * scale


# cabin wall gradient + panels + rivets
for y in range(S):
    t = y / S
    rect(0, y, S, y + 1, (int(16 + 22 * t), int(22 + 26 * t), int(52 + 40 * t)))
for x in range(0, S, 256):
    rect(x, 0, x + 3, S, (52, 66, 104))
for y in range(0, S, 256):
    rect(0, y, S, y + 3, (46, 60, 96))
for _ in range(90):
    circle(rng.randrange(S), rng.randrange(S), 3, (120, 140, 180))

# round window over Earth
WX, WY, WR = 330, 330, 285
circle(WX, WY, WR + 26, (70, 84, 110))
circle(WX, WY, WR + 12, (150, 168, 196))
circle(WX, WY, WR, (4, 8, 30))
for _ in range(220):
    a, r = rng.uniform(0, 6.283), WR * math.sqrt(rng.random()) * 0.97
    circle(int(WX + r * math.cos(a)), int(WY + r * math.sin(a)),
           rng.choice([1, 1, 2, 2, 3]), (255, 255, 240))
# Earth: clip by redrawing window ring after
ellipse(WX, WY + 370, 420, 330, (38, 110, 205))
for _ in range(26):
    ellipse(int(WX + rng.uniform(-300, 300)), int(WY + rng.uniform(90, 300)),
            rng.uniform(26, 86), rng.uniform(16, 48), (64, 170, 96))
for _ in range(40):
    ellipse(int(WX + rng.uniform(-330, 330)), int(WY + rng.uniform(70, 330)),
            rng.uniform(18, 58), rng.uniform(7, 20), (255, 255, 255))
# restore wall outside the window, then the rim
for y in range(S):
    for x in range(S):
        if math.hypot(x - WX, y - WY) > WR and x < WX + 430 and y > WY:
            t = y / S
            px(x, y, (int(16 + 22 * t), int(22 + 26 * t), int(52 + 40 * t)))
ring(WX, WY, WR + 6, 9, (150, 168, 196))
ring(WX, WY, WR - 4, 4, (130, 200, 255), 25, 155)
for i in range(12):
    a = i * math.pi / 6
    circle(int(WX + (WR + 19) * math.cos(a)), int(WY + (WR + 19) * math.sin(a)), 7, (52, 64, 86))
# satellite
rect(676, 134, 738, 156, (70, 120, 200))
rect(810, 134, 872, 156, (70, 120, 200))
rect(742, 128, 806, 162, (190, 200, 215))
circle(774, 145, 9, (255, 90, 90))

# corgi astronaut
CX, CY = 640, 560
rect(CX + 118, CY - 118, CX + 196, CY + 96, (196, 208, 224))       # backpack
rect(CX + 132, CY - 96, CX + 182, CY - 30, (120, 200, 235))
circle(CX + 157, CY + 34, 17, (255, 90, 90))
circle(CX + 157, CY + 72, 11, (90, 220, 140))
for dx, dy in [(-86, 128), (52, 142)]:                              # legs + boots
    line(CX + dx, CY + 78, CX + dx + 10, CY + dy, 26, (238, 242, 248))
    ellipse(CX + dx + 12, CY + dy + 4, 38, 21, (255, 150, 60))
line(CX + 128, CY + 62, CX + 196, CY + 18, 15, (226, 146, 74))      # tail
circle(CX + 200, CY + 14, 19, (255, 240, 220))
ellipse(CX, CY + 16, 150, 112, (240, 244, 250))                     # suit body
ellipse(CX, CY + 41, 92, 71, (255, 250, 238))                       # belly
rect(CX - 58, CY - 66, CX + 58, CY + 6, (52, 68, 96))              # chest panel
for i, c in enumerate([(255, 90, 90), (255, 205, 70), (90, 220, 140), (90, 180, 255)]):
    circle(CX - 36 + i * 24, CY - 42, 8, c)
rect(CX - 40, CY - 24, CX + 40, CY - 8, (140, 230, 255))
circle(CX + 96, CY - 58, 26, (255, 170, 50))                        # K9 patch
text(CX + 96, CY - 58, "K9", 3, (90, 40, 10))

HX, HY = CX - 8, CY - 196                                           # head + helmet
for sx in (-1, 1):
    poly([(HX + sx * 58, HY - 62), (HX + sx * 104, HY - 158), (HX + sx * 18, HY - 104)],
         (214, 128, 62))
    poly([(HX + sx * 56, HY - 78), (HX + sx * 88, HY - 138), (HX + sx * 30, HY - 100)],
         (255, 183, 170))
circle(HX, HY, 104, (232, 156, 82))
ellipse(HX, HY + 45, 78, 51, (255, 243, 226))
ellipse(HX, HY - 37, 104, 67, (240, 170, 96))
for sx in (-1, 1):                                                  # happy eyes, blush
    ring(HX + sx * 52, HY - 10, 24, 5, (60, 36, 20), 200, 340)
    circle(HX + sx * 84, HY + 34, 17, (255, 160, 160))
ellipse(HX, HY + 31, 21, 15, (52, 34, 30))                           # nose
circle(HX - 7, HY + 25, 5, (255, 255, 255))
ellipse(HX, HY + 72, 30, 24, (120, 44, 44))                         # slurping mouth
ellipse(HX, HY + 84, 18, 14, (255, 130, 150))
ring(HX, HY - 8, 138, 6, (205, 220, 238))                           # helmet
ring(HX - 26, HY - 31, 86, 7, (255, 255, 255), 150, 235)
rect(HX - 96, HY + 104, HX + 96, HY + 140, (150, 168, 196))

# ramen cup in the left paw
line(CX - 128, CY + 6, CX - 212, CY + 66, 24, (240, 244, 250))
circle(CX - 218, CY + 70, 27, (232, 156, 82))
KX, KY = CX - 268, CY + 96
poly([(KX - 74, KY - 44), (KX + 74, KY - 44), (KX + 52, KY + 74), (KX - 52, KY + 74)],
     (255, 112, 67))
poly([(KX - 74, KY - 44), (KX + 74, KY - 44), (KX + 66, KY + 6), (KX - 66, KY + 6)],
     (255, 150, 90))
ellipse(KX, KY - 44, 74, 18, (255, 214, 140))
ellipse(KX - 23, KY - 44, 21, 14, (255, 252, 240))                  # egg in cup
circle(KX - 23, KY - 44, 10, (255, 176, 32))
circle(KX + 34, KY - 44, 15, (255, 252, 248))                       # fish cake
ring(KX + 34, KY - 44, 9, 3, (255, 110, 150), 0, 300)
text(KX, KY + 34, "RAMEN", 4, (255, 255, 255))

# right paw, chopsticks, noodle bundle to the mouth
line(CX + 126, CY - 8, CX + 196, CY - 96, 24, (240, 244, 250))
circle(CX + 200, CY - 100, 27, (232, 156, 82))
TX, TY = HX + 6, HY + 108
for i in range(9):
    x0 = TX - 34 + i * 9
    pts = [(int(x0 + 13 * math.sin((y - TY) / 34 + i)), y) for y in range(TY, TY + 196, 14)]
    for a, b in zip(pts, pts[1:]):
        line(a[0], a[1], b[0], b[1], 3, (255, 205, 92))
line(CX + 196, CY - 104, TX + 26, TY - 6, 5, (146, 96, 52))
line(CX + 212, CY - 88, TX + 44, TY + 12, 5, (170, 116, 64))

# escaped zero-gravity food
for fx, fy, r in [(196, 726, 15), (884, 300, 13), (150, 470, 11), (920, 640, 16)]:
    circle(fx, fy, r, (255, 252, 248))
    ring(fx, fy, r - 5, 2, (255, 110, 150), 20, 320)
ellipse(886, 472, 30, 20, (255, 252, 240))
circle(886, 472, 13, (255, 176, 32))
for _ in range(46):
    x, y = rng.uniform(90, 950), rng.uniform(90, 900)
    if math.hypot(x - CX, y - CY) < 210:
        continue
    circle(int(x), int(y), rng.randint(3, 6), (255, 205, 92))
for i in range(5):
    pts = [(int(838 + 26 * math.sin(y / 26 + i * 1.3)), y) for y in range(196, 300, 12)]
    for a, b in zip(pts, pts[1:]):
        line(a[0], a[1], b[0], b[1], 3, (255, 205, 92))
for sx, sy in [(238, 842), (918, 812), (128, 640), (852, 120)]:
    line(sx - 16, sy, sx + 16, sy, 3, (255, 240, 170))
    line(sx, sy - 16, sx, sy + 16, 3, (255, 240, 170))

# caption ribbon
rect(212, 918, 812, 986, (10, 16, 44))
rect(212, 918, 812, 922, (255, 205, 92))
rect(212, 982, 812, 986, (255, 205, 92))
rect(212, 918, 216, 986, (255, 205, 92))
rect(808, 918, 812, 986, (255, 205, 92))
text(512, 952, "ZERO-G RAMEN BREAK", 5, (255, 226, 150))


def write_png(path):
    raw = bytearray()
    for y in range(S):
        raw.append(0)
        raw += buf[y * S * 3:(y + 1) * S * 3]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", S, S, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
os.makedirs(out_dir, exist_ok=True)
path = os.path.join(out_dir, "entry.png")
print("wrote", path, (S, S), write_png(path), "bytes")
