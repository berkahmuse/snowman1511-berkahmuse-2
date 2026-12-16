#!/usr/bin/env python3
"""Snowman ice-cream seller, first beach job. Deterministic PIL drawing."""
import math, os
from PIL import Image, ImageDraw, ImageFilter

S = 2048
OUT = "/output/entry.png"
INK = (43, 74, 92)
WHITE = (255, 253, 248)
SHADE = (196, 226, 238)
PINK = (255, 107, 139)
MINT = (94, 214, 190)

def lerp(a, b, t): return tuple(int(a[i] + (b[i]-a[i])*t) for i in range(3))

def grad(img, y0, y1, top, bot):
    d = ImageDraw.Draw(img)
    for y in range(y0, y1):
        d.line([(0, y), (S, y)], fill=lerp(top, bot, (y-y0)/max(1, y1-y0)))

def layer(): return Image.new("RGBA", (S, S), (0, 0, 0, 0))

def paste(base, lay, blur=0):
    if blur: lay = lay.filter(ImageFilter.GaussianBlur(blur))
    base.alpha_composite(lay)

def ell(d, box, fill, outline=None, w=10):
    d.ellipse(box, fill=fill, outline=outline, width=w if outline else 1)

def circ(d, cx, cy, r, fill, outline=None, w=10):
    ell(d, [cx-r, cy-r, cx+r, cy+r], fill, outline, w)

def thick(d, pts, fill, w):
    d.line(pts, fill=fill, width=w, joint="curve")
    for x, y in pts: circ(d, x, y, w//2, fill)

def drop(d, cx, cy, r, fill=(140, 220, 250), outline=INK):
    pts=[]
    for i in range(25):
        t=i/24*2*math.pi
        # teardrop: narrow top, round bottom
        x=cx+math.sin(t)*r*0.78*(0.55+0.45*math.sin(t/2)**2 if False else 1)
        y=cy-math.cos(t)*r*(1.25 if math.cos(t)>0 else 0.8)
        if math.cos(t)>0: x=cx+(x-cx)*(1-0.55*math.cos(t))
        pts.append((x,y))
    d.polygon(pts, fill=fill, outline=outline, width=7)
    circ(d, cx-r*0.28, cy+r*0.25, r*0.2, (255,255,255))

def cloud(d, cx, cy, s):
    for dx, dy, r in [(-150,20,95),(-40,-35,130),(90,-15,115),(180,25,80),(30,35,110)]:
        circ(d, cx+dx*s//100, cy+dy*s//100, r*s//100, (255,255,255,235))
    d.rounded_rectangle([cx-230*s//100, cy, cx+250*s//100, cy+80*s//100], 40, fill=(255,255,255,235))

def main():
    img = Image.new("RGBA", (S, S), (135, 216, 245, 255))
    grad(img, 0, 980, (86, 196, 242), (196, 240, 252))
    grad(img, 900, 1380, (28, 170, 196), (94, 216, 214))   # sea
    grad(img, 1320, S, (255, 226, 160), (250, 196, 120))   # sand
    d = ImageDraw.Draw(img)

    # sun with rays (top right, merciless)
    sx, sy = 1730, 310
    for i in range(12):
        a = i*math.pi/6 + 0.18
        thick(d, [(sx+math.cos(a)*300, sy+math.sin(a)*300),
                  (sx+math.cos(a)*405, sy+math.sin(a)*405)], (255, 190, 60), 34)
    circ(d, sx, sy, 272, (255, 214, 84), (240, 160, 40), 12)
    circ(d, sx-82, sy-92, 92, (255, 236, 150))
    # sun smug face
    d.arc([sx-150, sy-40, sx-30, sy+55], 15, 165, fill=(190,110,30), width=16)
    d.arc([sx+35, sy-40, sx+155, sy+55], 15, 165, fill=(190,110,30), width=16)
    d.arc([sx-85, sy+35, sx+90, sy+165], 20, 160, fill=(190,110,30), width=18)
    circ(d, sx-145, sy+72, 34, (255,170,90)); circ(d, sx+150, sy+72, 34, (255,170,90))

    cloud(d, 330, 250, 100); cloud(d, 1030, 165, 72); cloud(d, 620, 430, 55)
    # birds
    for bx, by, s in [(250,560,1),(430,610,0.7),(1180,470,0.8)]:
        d.arc([bx-55*s, by-30*s, bx, by+25*s], 200, 335, fill=INK, width=9)
        d.arc([bx, by-30*s, bx+55*s, by+25*s], 205, 340, fill=INK, width=9)

    # sea sparkles + wave foam
    for i in range(26):
        x = (i*173) % 2000 + 30; y = 960 + (i*67) % 330
        d.arc([x, y, x+110, y+42], 10, 170, fill=(220,250,252), width=10)
    for x in range(-40, S, 190):
        d.arc([x, 1295, x+210, 1395], 0, 180, fill=(255,255,255), width=22)
    d.rectangle([0, 1352, S, 1385], fill=(255, 246, 214))

    # distant sailboat
    d.polygon([(150,1010),(150,860),(270,1010)], fill=(255,255,255), outline=INK)
    d.polygon([(132,1010),(132,900),(55,1010)], fill=PINK, outline=INK)
    d.polygon([(35,1025),(300,1025),(255,1085),(80,1085)], fill=(255,150,80), outline=INK)

    # beach umbrella (left, tilted, far too small to save him)
    thick(d, [(300, 1470), (470, 760)], (150, 100, 70), 26)
    for i, col in enumerate([PINK, (255,255,255), (255,190,80), (255,255,255), PINK]):
        a0 = 180 + i*36
        d.pieslice([470-470, 760-330, 470+470, 760+330], a0, a0+36, fill=col, outline=INK, width=8)
    circ(d, 470, 425, 26, PINK, INK, 7)

    # ground shadow
    sh = layer(); sd = ImageDraw.Draw(sh)
    ell(sd, [330, 1810, 1830, 2020], (190, 130, 70, 110))
    paste(img, sh, 28); d = ImageDraw.Draw(img)

    # melting puddle spreading left under cart
    ell(d, [120, 1885, 980, 2035], (205, 238, 250), INK, 9)
    ell(d, [760, 1915, 1420, 2040], (205, 238, 250))
    ell(d, [250, 1925, 760, 2005], (235, 250, 255))
    circ(d, 205, 1945, 30, (235,250,255)); circ(d, 880, 1960, 22, (235,250,255))

    # ---- SNOWMAN body (behind cart) ----
    # waving left branch arm
    thick(d, [(430, 1120), (250, 930), (205, 720)], (122, 79, 48), 42)
    thick(d, [(205, 720), (120, 610)], (122, 79, 48), 30)
    thick(d, [(205, 720), (215, 575)], (122, 79, 48), 30)
    thick(d, [(205, 720), (315, 620)], (122, 79, 48), 30)
    # body: big squashed melting blob
    ell(d, [330, 930, 1230, 1780], WHITE, INK, 13)
    # melt drips on body sides
    for cx, ln in [(390,190),(500,120),(1120,210),(1210,130)]:
        d.rounded_rectangle([cx-38, 1180, cx+38, 1180+ln], 38, fill=WHITE)
        circ(d, cx, 1180+ln, 38, WHITE)
    # soft shading right + belly highlight
    sh = layer(); sd = ImageDraw.Draw(sh)
    ell(sd, [880, 1010, 1280, 1750], (170, 215, 235, 55))
    paste(img, sh, 45); d = ImageDraw.Draw(img)
    # buttons + bowtie (seller uniform!)
    for by in (1245, 1380):
        circ(d, 780, by, 34, INK); circ(d, 768, by-12, 10, (255,255,255))
    d.polygon([(780,1085),(650,1015),(650,1155)], fill=PINK, outline=INK)
    d.polygon([(780,1085),(910,1015),(910,1155)], fill=PINK, outline=INK)
    circ(d, 780, 1085, 42, (230, 70, 110), INK, 8)

    # ---- HEAD: big, squashed, brave ----
    ell(d, [405, 300, 1155, 1010], WHITE, INK, 14)
    # melting drips hanging off chin / cheeks
    for cx, y0, ln in [(470,830,150),(590,940,120),(1010,900,170),(1105,760,140)]:
        d.rounded_rectangle([cx-34, y0, cx+34, y0+ln], 34, fill=WHITE)
        circ(d, cx, y0+ln, 34, WHITE)
        drop(d, cx, y0+ln+95, 26)
    sh = layer(); sd = ImageDraw.Draw(sh)
    ell(sd, [900, 380, 1200, 980], (170, 215, 235, 50))
    paste(img, sh, 45); d = ImageDraw.Draw(img)

    # paper seller hat, tilted, sliding
    hat = layer(); hd = ImageDraw.Draw(hat)
    hd.polygon([(560,360),(1010,360),(930,120),(650,120)], fill=(255,255,255), outline=INK)
    for i, col in enumerate([PINK, MINT, PINK, MINT]):
        x0 = 650 + i*70
        hd.polygon([(x0,120),(x0+38,120),(x0+22,360),(x0-30,360)], fill=col)
    hd.rounded_rectangle([530, 330, 1040, 405], 34, fill=PINK, outline=INK, width=9)
    hat = hat.rotate(13, resample=Image.BICUBIC, center=(780, 360))
    img.alpha_composite(hat); d = ImageDraw.Draw(img)

    # face: eyes glancing right at melting arm, brave grin
    for ex in (625, 905):
        ell(d, [ex-72, 540, ex+72, 700], (255,255,255), INK, 10)
        circ(d, ex+30, 625, 40, INK); circ(d, ex+44, 608, 14, (255,255,255))
    # raised worried-but-brave brows
    thick(d, [(545, 505), (640, 462), (715, 492)], INK, 22)
    thick(d, [(825, 478), (920, 448), (995, 488)], INK, 22)
    # carrot nose pointing right
    d.polygon([(760, 695), (1095, 752), (765, 795)], fill=(255, 130, 45), outline=INK)
    thick(d, [(855, 718), (868, 762)], (220, 95, 30), 12)
    thick(d, [(940, 733), (948, 762)], (220, 95, 30), 10)
    # cheeks
    ell(d, [470, 745, 640, 845], (255, 170, 180))
    ell(d, [940, 745, 1100, 845], (255, 170, 180))
    # big brave grin with teeth (clipped mouth shape)
    mouth = layer(); md = ImageDraw.Draw(mouth)
    md.pieslice([600, 700, 970, 980], 0, 180, fill=(120, 45, 55))
    md.rectangle([600, 840, 970, 898], fill=(255,255,255))  # teeth band
    md.ellipse([700, 905, 870, 975], fill=(255, 120, 140))  # tongue
    mask = Image.new("L", (S, S), 0); mk = ImageDraw.Draw(mask)
    mk.pieslice([600, 700, 970, 980], 0, 180, fill=255)
    mouth.putalpha(mask); img.alpha_composite(mouth); d = ImageDraw.Draw(img)
    d.pieslice([600, 700, 970, 980], 0, 180, outline=INK, width=11)
    thick(d, [(615, 898), (955, 898)], INK, 8)
    for tx in (700, 785, 870):
        thick(d, [(tx, 845), (tx, 895)], INK, 8)
    # sweat drops flying off head
    drop(d, 360, 470, 44); drop(d, 1210, 430, 52); drop(d, 1300, 610, 38)
    drop(d, 330, 700, 34); drop(d, 1150, 250, 36)

    # ---- serving arm (right): branch melting, holding cone out ----
    thick(d, [(1120, 1150), (1400, 1010), (1620, 940)], (122, 79, 48), 44)
    thick(d, [(1620, 940), (1745, 855)], (122, 79, 48), 28)
    thick(d, [(1620, 940), (1760, 965)], (122, 79, 48), 28)
    # snow melting off the arm in drips
    for cx, cy, ln in [(1260,1085,120),(1420,1000,150),(1550,955,105)]:
        d.polygon([(cx-13,cy),(cx+13,cy),(cx+30,cy+ln*0.45),(cx+26,cy+ln*0.78),(cx,cy+ln),(cx-26,cy+ln*0.78),(cx-30,cy+ln*0.45)],
                  fill=WHITE, outline=INK, width=8)
        drop(d, cx, cy+ln+72, 28)
    # ice cream cone in hand, scoop also melting
    d.polygon([(1660, 880), (1830, 880), (1745, 1150)], fill=(232, 170, 95), outline=INK)
    for i in range(4):
        thick(d, [(1685+i*38, 905), (1715+i*22, 1030)], (190, 125, 60), 9)
        thick(d, [(1810-i*38, 905), (1780-i*22, 1030)], (190, 125, 60), 9)
    circ(d, 1745, 800, 118, PINK, INK, 11)
    circ(d, 1665, 845, 62, PINK); circ(d, 1830, 845, 62, PINK)
    d.rounded_rectangle([1695, 855, 1755, 985], 30, fill=PINK)
    drop(d, 1725, 1060, 28, fill=PINK)
    circ(d, 1700, 745, 34, (255, 190, 205))
    circ(d, 1745, 672, 30, (225, 40, 70), INK, 8)  # cherry
    thick(d, [(1745, 650), (1795, 600)], (90, 140, 60), 10)
    for cx, cy in [(1705,800),(1785,770),(1740,845)]:
        thick(d, [(cx-16, cy), (cx+16, cy-10)], (255,255,255), 11)

    # ---- ICE CREAM CART (foreground) ----
    # awning poles + striped canopy over cart right side
    thick(d, [(620, 1500), (620, 1180)], (150,100,70), 24)
    thick(d, [(1760, 1500), (1760, 1180)], (150,100,70), 24)
    for i in range(8):
        x0 = 540 + i*160; col = PINK if i % 2 == 0 else (255,255,255)
        d.polygon([(x0,1180),(x0+160,1180),(x0+205,1330),(x0-45,1330)], fill=col, outline=INK)
        d.pieslice([x0-45, 1270, x0+205, 1390], 0, 180, fill=col, outline=INK, width=8)
    # cart body
    d.rounded_rectangle([520, 1470, 1860, 1900], 55, fill=(255, 248, 238), outline=INK, width=13)
    for i in range(7):  # pastel stripes lower panel
        x0 = 560 + i*185
        col = [(255,183,197),(168,230,207),(255,223,186)][i % 3]
        d.rectangle([x0, 1725, x0+120, 1885], fill=col)
    d.rounded_rectangle([520, 1470, 1860, 1900], 55, outline=INK, width=13)
    d.rectangle([520, 1700, 1860, 1735], fill=MINT, outline=INK, width=8)
    # glass case with scoops
    d.rounded_rectangle([600, 1525, 1420, 1695], 40, fill=(215, 245, 252), outline=INK, width=10)
    scoop_cols = [PINK, (255,214,120), MINT, (170,150,255), (255,160,110), (140,220,250)]
    for i, col in enumerate(scoop_cols):
        cx = 700 + i*128
        circ(d, cx, 1615, 58, col, INK, 8)
        circ(d, cx-18, 1592, 16, (255,255,255))
    thick(d, [(650, 1665), (900, 1545)], (255,255,255), 20)
    # cone stack + tub on cart right
    for i in range(3):
        bx = 1495 + i*58
        d.polygon([(bx, 1565), (bx+52, 1565), (bx+26, 1685)], fill=(232,170,95), outline=INK)
    d.rounded_rectangle([1660, 1545, 1810, 1695], 26, fill=(140,220,250), outline=INK, width=9)
    ell(d, [1660, 1515, 1810, 1585], (255,255,255), INK, 9)
    # big painted cone emblem on front (no text)
    d.polygon([(1090, 1760), (1210, 1760), (1150, 1880)], fill=(232,170,95), outline=INK)
    circ(d, 1150, 1735, 58, PINK, INK, 9)
    # wheels + handle
    for wx in (700, 1680):
        circ(d, wx, 1935, 88, (90,70,60), INK, 11)
        circ(d, wx, 1935, 38, (255,214,120), INK, 8)
        for a in range(0, 360, 60):
            thick(d, [(wx,1935),(wx+math.cos(math.radians(a))*78, 1935+math.sin(math.radians(a))*78)], (255,240,210), 11)
    thick(d, [(1860, 1580), (1985, 1500)], INK, 26)
    thick(d, [(1985, 1500), (1985, 1610)], INK, 26)

    # ---- crab staring up (bottom left) ----
    cx, cy = 300, 1830
    for sgn in (-1, 1):
        for i in range(3):
            thick(d, [(cx+sgn*95, cy+25+i*8), (cx+sgn*(165+i*22), cy+70+i*26)], (235,100,70), 20)
        circ(d, cx+sgn*165, cy-95, 58, (255,120,80), INK, 9)   # claws
        d.pieslice([cx+sgn*165-58, cy-153, cx+sgn*165+58, cy-37],
                   300 if sgn > 0 else 160, 40 if sgn > 0 else 260, fill=(255,226,160))
        thick(d, [(cx+sgn*80, cy-30), (cx+sgn*150, cy-70)], (235,100,70), 30)
    ell(d, [cx-125, cy-80, cx+125, cy+85], (255,120,80), INK, 10)
    for ex in (cx-48, cx+48):  # eye stalks looking up-right at snowman
        thick(d, [(ex, cy-70), (ex+18, cy-140)], (235,100,70), 18)
        circ(d, ex+22, cy-155, 34, (255,255,255), INK, 8)
        circ(d, ex+34, cy-168, 15, INK)
    d.arc([cx-42, cy+5, cx+42, cy+62], 15, 165, fill=INK, width=10)
    ell(d, [cx-105, cy-5, cx-55, cy+35], (255,170,150)); ell(d, [cx+55, cy-5, cx+105, cy+35], (255,170,150))
    drop(d, cx+150, cy-190, 26)

    # starfish + shells + bucket
    def star(cx, cy, r, col):
        pts = []
        for i in range(10):
            a = -math.pi/2 + i*math.pi/5; rr = r if i % 2 == 0 else r*0.45
            pts.append((cx+math.cos(a)*rr, cy+math.sin(a)*rr))
        d.polygon(pts, fill=col, outline=INK)
        circ(d, cx, cy, 12, (255,255,255))
    star(1935, 1880, 78, (255,170,80)); star(120, 1560, 55, (255,140,170))
    for cx, cy in [(150,1720),(1960,1725),(90,1980)]:
        d.pieslice([cx-55, cy-45, cx+55, cy+55], 180, 360, fill=(255,205,220), outline=INK, width=8)
        for a in (-40, 0, 40):
            thick(d, [(cx, cy+8), (cx+math.sin(math.radians(a))*48, cy-math.cos(math.radians(a))*48)], (230,150,175), 7)

    # warm vignette glow from sun
    glow = layer(); gd = ImageDraw.Draw(glow)
    ell(gd, [1150, -350, 2350, 850], (255, 220, 130, 70))
    paste(img, glow, 120)

    out = img.convert("RGB").resize((1024, 1024), Image.LANCZOS)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    out.save(OUT, "PNG", optimize=True)

if __name__ == "__main__":
    main()
