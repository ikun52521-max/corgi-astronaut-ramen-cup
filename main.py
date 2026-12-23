#!/usr/bin/env python3
"""Corgi Astronaut Slurping Ramen in Zero Gravity.

Draws one original 1024x1024 picture with Pillow: a cheerful corgi in a
tiny astronaut suit floats beside a round station window over Earth,
trying to slurp instant ramen with chopsticks while noodles, broth
droplets, an egg and a fish cake drift away in zero gravity.
Writes /output/entry.png (MAKEFUN_OUTPUT_DIR overrides for local runs).
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 1024
rng = random.Random(20261223)
img = Image.new("RGB", (S, S), (10, 14, 38))
d = ImageDraw.Draw(img, "RGBA")


def font(size, bold=True):
    names = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ]
    for n in names:
        if os.path.exists(n):
            return ImageFont.truetype(n, size)
    return ImageFont.load_default()


def ellipse(box, **kw):
    d.ellipse(box, **kw)


def circle(cx, cy, r, **kw):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], **kw)


# ---------------- cabin wall + stars through the window ----------------
for y in range(S):
    t = y / S
    d.line([(0, y), (S, y)], fill=(int(16 + 22 * t), int(22 + 26 * t), int(52 + 40 * t)))
# wall panels
for x in range(0, S, 256):
    d.line([(x, 0), (x, S)], fill=(255, 255, 255, 26), width=3)
for y in range(0, S, 256):
    d.line([(0, y), (S, y)], fill=(255, 255, 255, 20), width=3)
for _ in range(90):  # rivets
    x, y = rng.randrange(S), rng.randrange(S)
    circle(x, y, 3, fill=(200, 215, 255, 70))

# big round window, upper left
WX, WY, WR = 330, 330, 285
circle(WX, WY, WR + 26, fill=(70, 84, 110))
circle(WX, WY, WR + 12, fill=(150, 168, 196))
circle(WX, WY, WR, fill=(4, 8, 30))
# stars inside window
for _ in range(220):
    a, r = rng.uniform(0, 6.283), WR * math.sqrt(rng.random()) * 0.97
    x, y = WX + r * math.cos(a), WY + r * math.sin(a)
    s = rng.choice([1, 1, 2, 2, 3])
    circle(x, y, s, fill=(255, 255, 240, rng.randrange(120, 256)))
# Earth filling the lower half of the window
earth = Image.new("RGBA", (S, S), (0, 0, 0, 0))
ed = ImageDraw.Draw(earth)
ed.ellipse([WX - 420, WY + 40, WX + 420, WY + 700], fill=(38, 110, 205, 255))
for _ in range(26):  # continents
    cx, cy = WX + rng.uniform(-300, 300), WY + rng.uniform(90, 300)
    r = rng.uniform(26, 86)
    ed.ellipse([cx - r, cy - r * 0.55, cx + r, cy + r * 0.55], fill=(64, 170, 96, 255))
for _ in range(40):  # clouds
    cx, cy = WX + rng.uniform(-330, 330), WY + rng.uniform(70, 330)
    r = rng.uniform(18, 58)
    ed.ellipse([cx - r, cy - r * 0.32, cx + r, cy + r * 0.32], fill=(255, 255, 255, 205))
mask = Image.new("L", (S, S), 0)
ImageDraw.Draw(mask).ellipse([WX - WR, WY - WR, WX + WR, WY + WR], fill=255)
img.paste(Image.composite(earth, Image.new("RGBA", (S, S), (0, 0, 0, 0)), mask), (0, 0), mask)
d = ImageDraw.Draw(img, "RGBA")
# atmosphere glow + window shine
d.arc([WX - WR, WY - WR, WX + WR, WY + WR], 25, 155, fill=(130, 200, 255, 220), width=10)
d.arc([WX - WR + 34, WY - WR + 34, WX + WR - 34, WY + WR - 34], 195, 265,
      fill=(255, 255, 255, 90), width=16)
for i in range(12):  # window bolts
    a = i * math.pi / 6
    circle(WX + (WR + 19) * math.cos(a), WY + (WR + 19) * math.sin(a), 7, fill=(52, 64, 86))
    circle(WX + (WR + 19) * math.cos(a) - 2, WY + (WR + 19) * math.sin(a) - 2, 2,
           fill=(210, 225, 245))
# a tiny satellite drifting past
d.rectangle([742, 128, 806, 162], fill=(190, 200, 215))
d.rectangle([676, 134, 738, 156], fill=(70, 120, 200))
d.rectangle([810, 134, 872, 156], fill=(70, 120, 200))
circle(774, 145, 9, fill=(255, 90, 90))

# ---------------- the corgi astronaut (center right) ----------------
CX, CY = 640, 560  # body center
# backpack
d.rounded_rectangle([CX + 118, CY - 118, CX + 196, CY + 96], 26, fill=(196, 208, 224))
d.rounded_rectangle([CX + 132, CY - 96, CX + 182, CY - 30], 14, fill=(120, 200, 235))
circle(CX + 157, CY + 34, 17, fill=(255, 90, 90))
circle(CX + 157, CY + 72, 11, fill=(90, 220, 140))
# stubby legs in suit boots, kicking happily
for dx, dy, rot in [(-86, 128, -0.5), (52, 142, 0.45)]:
    d.line([(CX + dx, CY + 78), (CX + dx + 34 * math.sin(rot), CY + dy)],
           fill=(238, 242, 248), width=52)
    ellipse([CX + dx + 34 * math.sin(rot) - 34, CY + dy - 18,
             CX + dx + 34 * math.sin(rot) + 40, CY + dy + 24], fill=(255, 150, 60))
# tail wagging out of the suit
d.line([(CX + 128, CY + 62), (CX + 196, CY + 18)], fill=(226, 146, 74), width=30)
circle(CX + 200, CY + 14, 19, fill=(255, 240, 220))
# suit body
ellipse([CX - 150, CY - 96, CX + 150, CY + 128], fill=(240, 244, 250))
ellipse([CX - 150, CY - 96, CX + 150, CY + 128], outline=(170, 184, 205), width=5)
ellipse([CX - 92, CY - 30, CX + 92, CY + 112], fill=(255, 250, 238))  # belly patch
# chest control panel
d.rounded_rectangle([CX - 58, CY - 66, CX + 58, CY + 6], 16, fill=(52, 68, 96))
for i, c in enumerate([(255, 90, 90), (255, 205, 70), (90, 220, 140), (90, 180, 255)]):
    circle(CX - 36 + i * 24, CY - 42, 8, fill=c)
d.rounded_rectangle([CX - 40, CY - 24, CX + 40, CY - 8], 7, fill=(140, 230, 255))
# mission patch
circle(CX + 96, CY - 58, 26, fill=(255, 170, 50))
circle(CX + 96, CY - 58, 26, outline=(200, 90, 30), width=4)
d.text((CX + 96, CY - 59), "K9", font=font(24), fill=(90, 40, 10), anchor="mm")

# head inside a glass helmet
HX, HY = CX - 8, CY - 196
# ears first (behind helmet glass, poking up)
for sx in (-1, 1):
    d.polygon([(HX + sx * 58, HY - 62), (HX + sx * 104, HY - 158), (HX + sx * 18, HY - 104)],
              fill=(214, 128, 62))
    d.polygon([(HX + sx * 56, HY - 78), (HX + sx * 88, HY - 138), (HX + sx * 30, HY - 100)],
              fill=(255, 183, 170))
circle(HX, HY, 104, fill=(232, 156, 82))                    # head
ellipse([HX - 78, HY - 6, HX + 78, HY + 96], fill=(255, 243, 226))  # muzzle blaze
ellipse([HX - 104, HY - 104, HX + 104, HY + 30], fill=(240, 170, 96))  # forehead
for sx in (-1, 1):  # happy closed eyes (upward arcs)
    d.arc([HX + sx * 52 - 26, HY - 34, HX + sx * 52 + 26, HY + 14], 200, 340,
          fill=(60, 36, 20), width=9)
    circle(HX + sx * 84, HY + 34, 17, fill=(255, 150, 150, 160))  # blush
ellipse([HX - 21, HY + 16, HX + 21, HY + 46], fill=(52, 34, 30))   # nose
circle(HX - 7, HY + 25, 5, fill=(255, 255, 255, 200))
# open slurping mouth with tongue
ellipse([HX - 30, HY + 48, HX + 30, HY + 96], fill=(120, 44, 44))
ellipse([HX - 18, HY + 70, HX + 18, HY + 98], fill=(255, 130, 150))
# helmet glass + ring
circle(HX, HY - 8, 138, fill=(170, 220, 255, 46))
d.ellipse([HX - 138, HY - 146, HX + 138, HY + 130], outline=(205, 220, 238), width=10)
d.arc([HX - 112, HY - 122, HX + 60, HY + 60], 150, 235, fill=(255, 255, 255, 190), width=13)
d.rounded_rectangle([HX - 96, HY + 104, HX + 96, HY + 140], 16, fill=(150, 168, 196))

# ---------------- ramen cup + chopsticks + floating noodles ----------------
# left paw holds the cup
d.line([(CX - 128, CY + 6), (CX - 212, CY + 66)], fill=(240, 244, 250), width=48)
circle(CX - 218, CY + 70, 27, fill=(232, 156, 82))
KX, KY = CX - 268, CY + 96  # cup center
d.polygon([(KX - 74, KY - 44), (KX + 74, KY - 44), (KX + 52, KY + 74), (KX - 52, KY + 74)],
          fill=(255, 112, 67))
d.polygon([(KX - 74, KY - 44), (KX + 74, KY - 44), (KX + 66, KY + 6), (KX - 66, KY + 6)],
          fill=(255, 150, 90))
ellipse([KX - 74, KY - 62, KX + 74, KY - 26], fill=(255, 214, 140))  # broth surface
ellipse([KX - 74, KY - 62, KX + 74, KY - 26], outline=(214, 90, 40), width=5)
d.text((KX, KY + 34), "RAMEN", font=font(27), fill=(255, 255, 255), anchor="mm")
# egg + fish cake bobbing in the cup
ellipse([KX - 44, KY - 58, KX - 2, KY - 30], fill=(255, 252, 240))
circle(KX - 23, KY - 44, 10, fill=(255, 176, 32))
circle(KX + 34, KY - 44, 15, fill=(255, 252, 248))
d.arc([KX + 24, KY - 54, KX + 44, KY - 34], 0, 300, fill=(255, 110, 150), width=5)
# right paw + chopsticks lifting noodles toward the mouth
d.line([(CX + 126, CY - 8), (CX + 196, CY - 96)], fill=(240, 244, 250), width=48)
circle(CX + 200, CY - 100, 27, fill=(232, 156, 82))
TX, TY = HX + 6, HY + 108  # noodle bundle hangs below the mouth
for i in range(9):  # wavy noodle strands from mouth down to the cup side
    x0 = TX - 34 + i * 9
    pts = [(x0 + 13 * math.sin((y - TY) / 34 + i), y) for y in range(TY, TY + 196, 14)]
    d.line(pts, fill=(255, 205, 92), width=6)
d.line([(CX + 196, CY - 104), (TX + 26, TY - 6)], fill=(146, 96, 52), width=9)   # chopstick 1
d.line([(CX + 212, CY - 88), (TX + 44, TY + 12)], fill=(170, 116, 64), width=9)  # chopstick 2
# escaped zero-gravity food drifting around
for (fx, fy, r) in [(196, 726, 15), (884, 300, 13), (150, 470, 11), (920, 640, 16)]:
    circle(fx, fy, r, fill=(255, 252, 248))
    d.arc([fx - r + 4, fy - r + 4, fx + r - 4, fy + r - 4], 20, 320,
          fill=(255, 110, 150), width=4)
ellipse([856, 452, 916, 492], fill=(255, 252, 240))  # floating egg
circle(886, 472, 13, fill=(255, 176, 32))
for _ in range(46):  # broth droplets + noodle bits
    x, y = rng.uniform(90, 950), rng.uniform(90, 900)
    if math.hypot(x - CX, y - CY) < 210:
        continue
    circle(x, y, rng.uniform(2.5, 6), fill=(255, 205, 92, 210))
for i in range(5):  # a stray noodle swirl top right
    pts = [(838 + 26 * math.sin(y / 26 + i * 1.3), y) for y in range(196, 300, 12)]
    d.line(pts, fill=(255, 205, 92), width=5)
# motion sparkles
for (sx, sy) in [(238, 842), (918, 812), (128, 640), (852, 120)]:
    d.line([(sx - 16, sy), (sx + 16, sy)], fill=(255, 240, 170), width=5)
    d.line([(sx, sy - 16), (sx, sy + 16)], fill=(255, 240, 170), width=5)

# caption ribbon
d.rounded_rectangle([212, 918, 812, 986], 30, fill=(10, 16, 44, 215))
d.rounded_rectangle([212, 918, 812, 986], 30, outline=(255, 205, 92), width=4)
d.text((512, 952), "ZERO-G RAMEN BREAK", font=font(40), fill=(255, 226, 150), anchor="mm")

img = img.filter(ImageFilter.SMOOTH_MORE)
out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
os.makedirs(out_dir, exist_ok=True)
path = os.path.join(out_dir, "entry.png")
img.save(path, optimize=True)
print("wrote", path, img.size, os.path.getsize(path), "bytes")
