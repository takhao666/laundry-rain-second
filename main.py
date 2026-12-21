#!/usr/bin/env python3
"""One Image: Rain Starts the Second the Laundry Goes Out.
Pure-stdlib supersampled raster cartoon -> one 1024x1024 PNG.
The joke in 2 seconds: sun still shining on the left, ONE dark smug
cloud parked exactly over the fresh laundry, the first fat raindrops
falling only on the clothes, one white shirt already spotted wet,
and the owner below, empty basket at her feet, arms up at the sky
in betrayal.
"""
import math, os, struct, zlib

S = 2                 # supersample factor
W = H = 1024
CW, CH = W * S, H * S
rows = [bytearray(CW * 3) for _ in range(CH)]

def C(hexs):
    return (int(hexs[1:3], 16), int(hexs[3:5], 16), int(hexs[5:7], 16))

INK   = C("#22303f")
SKY   = C("#8fd8f2")
SKY2  = C("#c9f0fb")
SUN   = C("#ffd83d")
SUN2  = C("#ffb703")
CLOUD = C("#46586e")
CLOUD2= C("#5d7189")
CLOUD3= C("#33435a")
GRASS = C("#58b368")
GRASS2= C("#3f9152")
WOOD  = C("#8a5a33")
WHITE = C("#ffffff")
WET   = C("#9db8cc")
RAIN  = C("#1d7fd6")
RAIN2 = C("#63b8f2")
RED   = C("#ef476f")
BLUE  = C("#4361ee")
YELL  = C("#ffd166")
TEAL  = C("#06d6a0")
SKIN  = C("#ffc9a3")
HAIR  = C("#5b3427")
SHIRT = C("#ff8fa3")

def px(x, y, col):
    x, y = int(x), int(y)
    if 0 <= x < CW and 0 <= y < CH:
        r = rows[y]; i = x * 3
        r[i], r[i+1], r[i+2] = col

def span(y, x0, x1, col):
    y = int(y)
    if y < 0 or y >= CH:
        return
    x0 = max(0, int(x0)); x1 = min(CW - 1, int(x1))
    if x1 < x0:
        return
    r = rows[y]
    seg = bytes(col) * (x1 - x0 + 1)
    r[x0*3:(x1+1)*3] = seg

def rect(x0, y0, x1, y1, col):
    for y in range(int(y0*S), int(y1*S)):
        span(y, x0*S, x1*S, col)

def ellipse(cx, cy, rx, ry, col):
    cx, cy, rx, ry = cx*S, cy*S, rx*S, ry*S
    for y in range(int(cy-ry), int(cy+ry)+1):
        t = (y-cy)/ry
        if abs(t) > 1: continue
        dx = rx*math.sqrt(1-t*t)
        span(y, cx-dx, cx+dx, col)

def circle(cx, cy, r, col):
    ellipse(cx, cy, r, r, col)

def poly(pts, col):
    p = [(x*S, y*S) for x, y in pts]
    ys = [q[1] for q in p]
    for y in range(int(min(ys)), int(max(ys))+1):
        xs = []
        n = len(p)
        for i in range(n):
            x0, y0 = p[i]; x1, y1 = p[(i+1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y-y0)*(x1-x0)/(y1-y0))
        xs.sort()
        for i in range(0, len(xs)-1, 2):
            span(y, xs[i], xs[i+1], col)

def line(x0, y0, x1, y1, w, col):
    d = math.hypot(x1-x0, y1-y0)
    steps = max(1, int(d*S))
    for i in range(steps+1):
        t = i/steps
        circle(x0+(x1-x0)*t, y0+(y1-y0)*t, w/2, col)

def outline_poly(pts, w=7, col=INK):
    n = len(pts)
    for i in range(n):
        x0, y0 = pts[i]; x1, y1 = pts[(i+1) % n]
        line(x0, y0, x1, y1, w, col)

def ring(cx, cy, r, w, col):
    steps = max(24, int(2*math.pi*r*S/2))
    for i in range(steps+1):
        a = 2*math.pi*i/steps
        circle(cx+r*math.cos(a), cy+r*math.sin(a), w/2, col)

def arc(cx, cy, r, a0, a1, w, col):
    steps = max(12, int(abs(a1-a0)*r*S/2))
    for i in range(steps+1):
        a = a0 + (a1-a0)*i/steps
        circle(cx+r*math.cos(a), cy+r*math.sin(a), w/2, col)

# ---------- sky: sunny left, gloom creeping from the right ----------
for y in range(CH):
    t = y/CH
    # vertical gradient sky
    base = tuple(int(SKY2[i]+(SKY[i]-SKY2[i])*t) for i in range(3))
    span(y, 0, CW-1, base)
# gloom only under the cloud: a soft-edged shadow column over the laundry,
# so the left stays sunny and the rain clearly targets the clothes
for i, (x0, col) in enumerate(((585, "#a8dcef"), (640, "#93c9de"), (720, "#82bcd4"))):
    rect(x0, 0, 1024, 880, C(col))

# sun, top-left, still shining
for a in range(0, 360, 30):
    rad = math.radians(a)
    line(150+95*math.cos(rad), 150+95*math.sin(rad),
         150+140*math.cos(rad), 150+140*math.sin(rad), 16, SUN2)
circle(150, 150, 88, SUN)
ring(150, 150, 88, 8, INK)
circle(122, 138, 9, INK); circle(178, 138, 9, INK)
arc(150, 158, 34, math.radians(20), math.radians(160), 8, INK)  # cheerful, oblivious
circle(102, 168, 14, C("#ffb703")); circle(198, 168, 14, C("#ffb703"))

# small innocent white cloud on the sunny side
for cx, cy, r in ((330, 120, 42), (375, 105, 52), (425, 122, 40)):
    circle(cx, cy, r, WHITE)
rect(300, 118, 455, 152, WHITE)

# ---------- ground ----------
rect(0, 868, 1024, 1024, GRASS)
rect(0, 868, 1024, 892, GRASS2)
for gx in range(20, 1024, 46):
    line(gx, 1000, gx-8, 962, 6, GRASS2)
    line(gx+14, 1004, gx+24, 968, 6, GRASS2)
# fence hint behind
for fx in range(0, 1024, 128):
    rect(fx+8, 792, fx+34, 884, C("#c98d5a"))
rect(0, 812, 1024, 832, C("#b57a45"))

# ---------- poles + sagging line ----------
for px_ in (120, 914):
    rect(px_-13, 300, px_+13, 900, WOOD)
    outline_poly([(px_-13, 300), (px_+13, 300), (px_+13, 900), (px_-13, 900)], 6)
    rect(px_-52, 318, px_+52, 340, WOOD)
    outline_poly([(px_-52, 318), (px_+52, 318), (px_+52, 340), (px_-52, 340)], 6)

def line_y(x):
    # sag between poles
    t = (x-120)/(914-120)
    return 345 + 58*4*t*(1-t)

pts = [(120+ i*8, line_y(120+i*8)) for i in range(100)]
for i in range(len(pts)-1):
    line(pts[i][0], pts[i][1], pts[i+1][0], pts[i+1][1], 7, INK)

def pin(x, col=YELL):
    y = line_y(x)
    rect(x-9, y-26, x+9, y+16, col)
    outline_poly([(x-9, y-26), (x+9, y-26), (x+9, y+16), (x-9, y+16)], 5)

# ---------- laundry (big, thumbnail-readable) ----------
# red dress (left)
dx = 215; dy = line_y(dx)
dress = [(dx-38, dy+6), (dx+38, dy+6), (dx+30, dy+95), (dx+78, dy+235),
         (dx-78, dy+235), (dx-30, dy+95)]
poly(dress, RED); outline_poly(dress, 8)
for sx, sy in ((-40, 180), (5, 205), (42, 165), (-8, 140)):
    circle(dx+sx, dy+sy, 11, WHITE)
pin(dx-30); pin(dx+30)

# THE white shirt (centre) — already spotted wet
sx = 455; sy = line_y(sx)
shirt = [(sx-78, sy+4), (sx-138, sy+58), (sx-104, sy+122), (sx-72, sy+98),
         (sx-72, sy+252), (sx+72, sy+252), (sx+72, sy+98), (sx+104, sy+122),
         (sx+138, sy+58), (sx+78, sy+4), (sx+34, sy+26), (sx-34, sy+26)]
poly(shirt, WHITE); outline_poly(shirt, 9)
arc(sx, sy+6, 36, math.radians(15), math.radians(165), 8, INK)
# wet spots: irregular dark damp patches with drip trails running down,
# so they read as soaked cloth, not polka dots
for wx, wy, wr in ((-42, 80, 19), (30, 64, 14), (52, 130, 21), (-16, 152, 24),
                   (10, 208, 17), (-56, 202, 13), (58, 216, 12)):
    ellipse(sx+wx, sy+wy, wr, wr*0.72, C("#7fa3bd"))
    ellipse(sx+wx-wr*0.45, sy+wy+wr*0.3, wr*0.55, wr*0.42, C("#7fa3bd"))
    ellipse(sx+wx+wr*0.4, sy+wy-wr*0.25, wr*0.5, wr*0.4, C("#8fb2c9"))
    line(sx+wx, sy+wy+wr*0.5, sx+wx-2, sy+wy+wr*0.5+16, 6, C("#a9c6da"))
pin(sx-58, RED); pin(sx+58, RED)

# blue trousers (right of shirt)
tx = 665; ty = line_y(tx)
trousers = [(tx-62, ty+4), (tx+62, ty+4), (tx+54, ty+248), (tx+10, ty+248),
            (tx, ty+110), (tx-10, ty+248), (tx-54, ty+248)]
poly(trousers, BLUE); outline_poly(trousers, 8)
rect(tx-62, ty+4, tx+62, ty+34, C("#2f4bd7"))
pin(tx-44, TEAL); pin(tx+44, TEAL)

# yellow towel (far right)
wx = 828; wy = line_y(wx)
towel = [(wx-56, wy+4), (wx+56, wy+4), (wx+56, wy+205), (wx-56, wy+205)]
poly(towel, YELL); outline_poly(towel, 8)
rect(wx-56, wy+150, wx+56, wy+178, C("#f4a261"))
rect(wx-56, wy+44, wx+56, wy+66, C("#f4a261"))
pin(wx-38); pin(wx+38)

# ---------- THE cloud: one dark smug cloud, parked over the laundry ----------
for cx, cy, r in ((430, 215, 92), (545, 165, 118), (675, 150, 128),
                  (800, 175, 108), (895, 225, 82), (620, 225, 110), (760, 235, 96)):
    circle(cx, cy, r, CLOUD)
rect(360, 205, 960, 292, CLOUD)
for cx, cy, r in ((545, 150, 80), (675, 132, 88), (800, 160, 72)):
    circle(cx, cy, r, CLOUD2)
for cx, cy, r in ((470, 250, 78), (610, 262, 88), (750, 262, 88), (865, 248, 72)):
    ellipse(cx, cy, r, r*0.5, C("#3d5069"))  # softly darker rounded belly
# smug face looking down at the laundry
ellipse(625, 205, 17, 22, WHITE); ellipse(715, 205, 17, 22, WHITE)
circle(625, 214, 8, INK); circle(715, 214, 8, INK)          # pupils down
line(598, 168, 652, 180, 10, INK)                            # brows, smug slant
line(742, 168, 688, 180, 10, INK)
arc(670, 232, 42, math.radians(15), math.radians(150), 9, INK)  # grin
# a single drip forming at the belly edge
ellipse(455, 308, 11, 17, RAIN)

# ---------- first fat raindrops: ONLY under the cloud, only on laundry ----------
# varied heights/sizes so they fall, not hang in a row; lowest drops are
# already hitting the shirt, trousers and towel
drops = [(398, 352, 1.0), (462, 322, 0.8), (528, 378, 1.15), (598, 330, 0.85),
         (664, 392, 1.1), (732, 338, 0.9), (798, 384, 1.05), (878, 346, 0.85),
         (432, 448, 1.2), (566, 470, 1.0), (702, 462, 1.15), (842, 478, 1.0),
         (498, 528, 0.95), (636, 545, 1.05), (776, 532, 0.9), (905, 452, 0.8)]
for dx_, dy_, sc in drops:
    line(dx_-16*sc, dy_-58*sc, dx_-5*sc, dy_-18*sc, 9, RAIN2)  # streak
    poly([(dx_, dy_-28*sc), (dx_+16*sc, dy_+9*sc), (dx_+9*sc, dy_+24*sc),
          (dx_-9*sc, dy_+24*sc), (dx_-16*sc, dy_+9*sc)], RAIN)  # fat drop
    circle(dx_-5*sc, dy_+7*sc, 4*sc, WHITE)
# splashes where drops hit the shirt / ground
for sx_, sy_ in ((455, 470), (665, 640), (828, 585)):
    arc(sx_, sy_, 20, math.radians(200), math.radians(340), 6, RAIN)
for sx_, sy_ in ((470, 930), (700, 945), (845, 925)):
    ellipse(sx_, sy_, 44, 11, RAIN2)
    ellipse(sx_, sy_, 44, 11, RAIN2)

# ---------- owner: below, empty basket, arms up in betrayal ----------
ox, oy = 330, 660            # head centre (raised so shoes stay in frame)
# body (pink top, teal skirt) leaning back, looking up
body = [(ox-58, oy+78), (ox+58, oy+78), (ox+86, oy+238), (ox-86, oy+238)]
poly(body, SHIRT); outline_poly(body, 8)
skirt = [(ox-86, oy+180), (ox+86, oy+180), (ox+104, oy+272), (ox-104, oy+272)]
poly(skirt, TEAL); outline_poly(skirt, 8)
# legs + shoes
line(ox-38, oy+268, ox-44, oy+322, 30, SKIN)
line(ox+38, oy+268, ox+52, oy+322, 30, SKIN)
ellipse(ox-52, oy+330, 34, 15, RED); ellipse(ox+62, oy+330, 34, 15, RED)
# arms thrown up at the sky
line(ox-52, oy+105, ox-150, oy-38, 34, SKIN)
line(ox+52, oy+105, ox+158, oy-52, 34, SKIN)
for fx, fy in ((-178, -84), (-154, -94), (-128, -82), (138, -98), (164, -108), (190, -92)):
    line(ox+fx*0.88, oy+fy*0.8, ox+fx, oy+fy, 13, SKIN)
circle(ox-156, oy-48, 26, SKIN); circle(ox+164, oy-62, 26, SKIN)
# sleeves
circle(ox-62, oy+92, 34, SHIRT); circle(ox+62, oy+92, 34, SHIRT)
# head, face tilted up
circle(ox, oy, 86, SKIN); ring(ox, oy, 86, 8, INK)
# hair bun + sweep
circle(ox-6, oy-92, 40, HAIR)
arc(ox, oy-6, 84, math.radians(180), math.radians(355), 34, HAIR)
# eyes wide, looking up at the cloud
ellipse(ox-34, oy-14, 17, 23, WHITE); ellipse(ox+34, oy-14, 17, 23, WHITE)
circle(ox-30, oy-26, 8, INK); circle(ox+38, oy-26, 8, INK)
# raised despairing brows
arc(ox-34, oy-38, 24, math.radians(195), math.radians(330), 8, INK)
arc(ox+34, oy-38, 24, math.radians(210), math.radians(345), 8, INK)
# mouth: open wail
ellipse(ox, oy+42, 24, 32, C("#7a2e35"))
ellipse(ox, oy+58, 15, 13, C("#e56b7a"))
ring(ox, oy+42, 26, 6, INK)
# cheeks flushed
circle(ox-58, oy+26, 15, C("#ffb3a0")); circle(ox+58, oy+26, 15, C("#ffb3a0"))
# one raindrop has just landed on her forehead
poly([(ox+8, oy-96), (ox+22, oy-70), (ox+15, oy-58), (ox+1, oy-58), (ox-6, oy-70)], RAIN)
# clothespin still in her other hand story: pin clipped to her collar
rect(ox+44, oy+72, ox+62, oy+112, YELL)
outline_poly([(ox+44, oy+72), (ox+62, oy+72), (ox+62, oy+112), (ox+44, oy+112)], 5)

# empty laundry basket, tipped at her feet — she JUST finished
bx, by = 560, 948
basket = [(bx-105, by-62), (bx+105, by-62), (bx+78, by+52), (bx-78, by+52)]
poly(basket, C("#f2f2f2")); outline_poly(basket, 8)
for i in range(-3, 4):
    line(bx+i*27, by-58, bx+i*20, by+48, 7, C("#b9c6d2"))
line(bx-98, by-22, bx+98, by-22, 7, C("#b9c6d2"))
line(bx-88, by+16, bx+88, by+16, 7, C("#b9c6d2"))
arc(bx, by-62, 105, math.radians(180), math.radians(360), 9, INK)
# one last dry sock left in the basket, about to get wet
sock = [(bx-16, by-96), (bx+22, by-96), (bx+22, by-52), (bx+52, by-34),
        (bx+48, by-8), (bx-16, by-14)]
poly(sock, WHITE); outline_poly(sock, 7)
rect(bx-16, by-96, bx+22, by-78, RED)

# ---------- downsample + write PNG ----------
def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        r0, r1 = rows[2*y], rows[2*y+1]
        for x in range(W):
            i = 6*x
            raw.append((r0[i]+r0[i+3]+r1[i]+r1[i+3])//4)
            raw.append((r0[i+1]+r0[i+4]+r1[i+1]+r1[i+4])//4)
            raw.append((r0[i+2]+r0[i+5]+r1[i+2]+r1[i+5])//4)
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag+data) & 0xffffffff)
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)

def main():
    out = "/output/entry.png"
    try:
        os.makedirs("/output", exist_ok=True)
        n = write_png(out)
    except OSError:
        out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
        n = write_png(out)
    print(f"wrote {out} {W}x{H} {n} bytes")

if __name__ == "__main__":
    main()
