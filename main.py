#!/usr/bin/env python3
"""Snowman ice-cream seller pretending not to melt. Pure stdlib rasterizer."""
import math, os, struct, zlib

W = H = 1024
buf = bytearray(W * H * 3)

class Rng:  # tiny LCG, deterministic speckles
    def __init__(self, seed): self.s = seed
    def _next(self):
        self.s = (self.s * 1103515245 + 12345) & 0x7fffffff
        return self.s / 0x7fffffff
    def uniform(self, a, b): return a + (b - a) * self._next()
    def choice(self, seq): return seq[int(self._next() * len(seq)) % len(seq)]

rng = Rng(1511)

def clamp(v, a=0, b=255):
    return a if v < a else b if v > b else int(v)

def span(y, x0, x1, c):
    if y < 0 or y >= H: return
    x0 = max(0, int(x0)); x1 = min(W - 1, int(x1))
    if x1 < x0: return
    i = (y * W + x0) * 3
    buf[i:i + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)

def span_a(y, x0, x1, c, a):
    if y < 0 or y >= H: return
    x0 = max(0, int(x0)); x1 = min(W - 1, int(x1))
    ia = 255 - a
    for x in range(x0, x1 + 1):
        i = (y * W + x) * 3
        buf[i] = (c[0] * a + buf[i] * ia) // 255
        buf[i+1] = (c[1] * a + buf[i+1] * ia) // 255
        buf[i+2] = (c[2] * a + buf[i+2] * ia) // 255

def rect(x0, y0, x1, y1, c, a=None):
    for y in range(int(y0), int(y1) + 1):
        (span if a is None else lambda yy, s, e, cc: span_a(yy, s, e, cc, a))(y, x0, x1, c)

def grad(y0, y1, c0, c1, x0=0, x1=W-1):
    for y in range(int(y0), int(y1) + 1):
        t = (y - y0) / max(1, y1 - y0)
        span(y, x0, x1, tuple(clamp(c0[i] + (c1[i]-c0[i]) * t) for i in range(3)))

def ellipse(cx, cy, rx, ry, c, a=None):
    if rx <= 0 or ry <= 0: return
    for y in range(int(cy-ry), int(cy+ry)+1):
        t = (y - cy) / ry
        if abs(t) > 1: continue
        dx = rx * math.sqrt(max(0.0, 1 - t*t))
        if a is None: span(y, cx-dx, cx+dx, c)
        else: span_a(y, cx-dx, cx+dx, c, a)

def circle(cx, cy, r, c, a=None):
    ellipse(cx, cy, r, r, c, a)

def poly(pts, c, a=None):
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys))+1):
        xs = []
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]; x1, y1 = pts[(i+1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs)-1, 2):
            if a is None: span(y, xs[i], xs[i+1], c)
            else: span_a(y, xs[i], xs[i+1], c, a)

def line(x0, y0, x1, y1, w, c, a=None):
    d = math.hypot(x1-x0, y1-y0)
    steps = max(1, int(d / max(1.0, w*0.35)))
    for i in range(steps+1):
        t = i / steps
        circle(x0+(x1-x0)*t, y0+(y1-y0)*t, w/2, c, a)

def arc(cx, cy, rx, ry, a0, a1, w, c):
    steps = max(8, int(abs(a1-a0) * max(rx, ry) / 4))
    prev = None
    for i in range(steps+1):
        t = a0 + (a1-a0) * i / steps
        p = (cx + rx*math.cos(t), cy + ry*math.sin(t))
        if prev: line(prev[0], prev[1], p[0], p[1], w, c)
        prev = p

def rrect(x0, y0, x1, y1, r, c, a=None):
    rect(x0+r, y0, x1-r, y1, c, a); rect(x0, y0+r, x1, y1-r, c, a)
    for cx, cy in ((x0+r,y0+r),(x1-r,y0+r),(x0+r,y1-r),(x1-r,y1-r)):
        circle(cx, cy, r, c, a)

def outline_ellipse(cx, cy, rx, ry, w, c):
    arc(cx, cy, rx, ry, 0, math.tau, w, c)

def drop(cx, cy, s, c=(90,190,245)):
    circle(cx, cy+s*0.35, s*0.62, c)
    poly([(cx-s*0.55, cy+s*0.25),(cx+s*0.55, cy+s*0.25),(cx, cy-s)], c)
    circle(cx-s*0.22, cy+s*0.28, s*0.16, (225,248,255))

def star(cx, cy, r, c, rot=-math.pi/2):
    pts = []
    for i in range(10):
        rr = r if i % 2 == 0 else r*0.48
        t = rot + i*math.pi/5
        pts.append((cx+rr*math.cos(t), cy+rr*math.sin(t)))
    poly(pts, c)

# ---------- sky, sun, sea, sand ----------
grad(0, 560, (38,132,225), (178,232,250))
grad(500, 665, (24,170,196), (62,205,205))          # sea
grad(650, 1023, (250,220,150), (238,178,102))       # sand
# sun rays
for i in range(12):
    t = i*math.tau/12 + 0.18
    cx, cy = 892, 128
    p1 = (cx+118*math.cos(t-0.10), cy+118*math.sin(t-0.10))
    p2 = (cx+205*math.cos(t), cy+205*math.sin(t))
    p3 = (cx+118*math.cos(t+0.10), cy+118*math.sin(t+0.10))
    poly([p1,p2,p3], (255,196,48))
circle(892,128,122,(255,190,35)); circle(892,128,104,(255,214,64)); circle(892,128,84,(255,232,110))
circle(862,98,22,(255,248,180),a=170)
# sun face: smug grin (the antagonist)
circle(862,118,8,(160,95,10)); circle(922,118,8,(160,95,10))
arc(892,132,34,24,0.25,math.pi-0.25,7,(160,95,10))
ellipse(838,148,15,9,(255,150,80),a=150); ellipse(946,148,15,9,(255,150,80),a=150)
# clouds
def cloud(cx,cy,s):
    for dx,dy,r in ((-70,12,42),(-25,-14,55),(35,-8,50),(78,14,38),(0,18,55)):
        ellipse(cx+dx*s,cy+dy*s,r*s,r*0.62*s,(255,255,255))
    ellipse(cx,cy+30*s,95*s,20*s,(205,235,250),a=120)
cloud(185,118,1.0); cloud(520,82,0.72); cloud(655,205,0.55)
# seagulls
for gx,gy,s in ((350,215,1.0),(445,260,0.75),(120,300,0.8)):
    arc(gx-24*s,gy,24*s,15*s,math.pi*1.08,math.pi*1.92,6*s,(45,80,110))
    arc(gx+24*s,gy,24*s,15*s,math.pi*1.08,math.pi*1.92,6*s,(45,80,110))
# sea sparkle + waves + boat
for _ in range(90):
    x=rng.uniform(10,1010); y=rng.uniform(525,640); l=rng.uniform(12,42)
    line(x,y,x+l,y,4,(225,252,255),a=150)
for wx in range(-40,1060,120):
    arc(wx,662,62,17,math.pi,math.tau,9,(255,255,255))
poly([(118,585),(205,585),(188,610),(134,610)],(215,70,60))
line(162,585,162,505,6,(110,70,40))
poly([(168,512),(168,578),(215,578)],(255,255,255))
poly([(156,522),(156,578),(120,578)],(255,205,80))
# sand speckles + shells
for _ in range(650):
    x=rng.uniform(5,1018); y=rng.uniform(675,1018)
    circle(x,y,rng.uniform(1.2,3.2), rng.choice([(222,165,90),(255,235,180),(205,145,75)]), a=170)
star(105,945,34,(255,130,95)); circle(105,945,7,(255,190,140))
star(940,960,27,(245,105,140))

# ---------- shadows ----------
ellipse(300,888,245,34,(165,105,55),a=95)
ellipse(705,902,215,36,(165,105,55),a=95)

# ---------- ice-cream cart (left) ----------
# umbrella pole + canopy stripes
line(292,300,292,690,13,(120,78,45))
cx,cy,rx,ry=292,318,272,128
for i in range(10):
    a0=math.pi + i*math.pi/10; a1=math.pi+(i+1)*math.pi/10
    pts=[(cx,cy-18)]
    for j in range(7):
        t=a0+(a1-a0)*j/6
        pts.append((cx+rx*math.cos(t), cy+ry*math.sin(t)))
    poly(pts, (240,72,92) if i%2==0 else (255,246,230))
for i in range(10):  # scalloped lower rim only
    x = cx - rx + (i+0.5)*(2*rx/10)
    circle(x, cy+6, 26, (240,72,92) if i%2==0 else (255,246,230))
circle(cx,cy-ry-8,17,(255,190,45)); line(cx,cy-ry-8,cx,cy-38,9,(120,78,45))
arc(cx,cy,rx,ry,math.pi,math.tau,6,(190,45,70))
# bunting under canopy
cols=[(255,190,45),(60,200,190),(240,72,92),(120,170,255)]
for i in range(9):
    x=78+i*53; y=430+18*math.sin(i/8*math.pi)
    poly([(x,y),(x+42,y),(x+21,y+44)], cols[i%4])
line(70,428,512,428,4,(120,78,45))
# cart body
rrect(92,610,500,852,26,(38,150,150))
rrect(108,626,484,836,20,(255,248,228))
rrect(92,610,500,668,24,(240,72,92))
for x in range(120,485,46): circle(x,640,13,(255,246,230))
# glass case with scoops
rrect(128,690,356,812,16,(170,228,242))
for i,(sx,sc) in enumerate([(168,(245,110,155)),(222,(120,220,170)),(276,(255,205,80)),(326,(150,95,60))]):
    circle(sx,748,34,sc); circle(sx-11,736,10,(255,255,255),a=150)
    poly([(sx-24,772),(sx+24,772),(sx,812)],(215,150,80))
line(140,700,215,800,13,(255,255,255),a=95); line(205,700,275,800,9,(255,255,255),a=80)
outline_ellipse(242,751,116,63,5,(90,160,180))
# big cone sign on cart side (no text)
poly([(392,742),(462,742),(427,828)],(222,158,84))
for yy in (758,782,806): line(404+(yy-742)*0.22,yy,450-(yy-742)*0.22,yy,5,(175,110,55))
circle(427,716,42,(245,110,155)); circle(402,732,27,(245,110,155)); circle(452,732,27,(245,110,155))
circle(412,700,11,(255,255,255),a=160); circle(427,672,12,(215,35,55)); line(427,672,442,650,5,(70,130,60))
# wheels + handle
for wx in (165,432):
    circle(wx,862,43,(70,55,50)); circle(wx,862,29,(245,230,200)); circle(wx,862,11,(240,72,92))
    for k in range(4):
        t=k*math.pi/4; line(wx-26*math.cos(t),862-26*math.sin(t),wx+26*math.cos(t),862+26*math.sin(t),5,(180,160,130))
line(500,700,552,672,13,(120,78,45))

# ---------- snowman vendor (right) ----------
# melt puddle
for px,py,prx,pry in ((705,902,235,42),(545,892,85,24),(865,894,92,26),(705,884,170,30)):
    ellipse(px,py,prx,pry,(150,218,245),a=215)
ellipse(660,892,90,15,(230,250,255),a=170); ellipse(790,902,60,11,(230,250,255),a=150)
# stick legs/feet slump: small base mound
ellipse(705,862,178,72,(245,251,255))
ellipse(705,862,178,72,(170,215,245),a=60)
# body
ellipse(705,712,168,182,(252,254,255))
ellipse(790,780,72,105,(185,225,250),a=70)        # cool shadow side
outline_ellipse(705,712,168,182,5,(165,205,235))
# melting drips off body
for dx,dy,ln in ((-150,700,86),(-128,790,60),(152,690,100),(132,800,54)):
    rrect(705+dx-17,dy,705+dx+17,dy+ln,17,(240,250,255))
    circle(705+dx,dy+ln+12,15,(240,250,255))
# apron
poly([(618,640),(792,640),(830,838),(580,838)],(255,250,238))
poly([(618,640),(792,640),(806,730),(604,730)],(255,255,255))
for i,x in enumerate(range(612,812,40)):  # apron stripes
    poly([(x,646),(x+19,646),(x+30,832),(x+8,832)], (240,110,130) if i%2==0 else (120,210,205))
rrect(660,758,750,824,12,(255,255,255))
line(660,762,750,762,5,(210,190,180)); line(660,762,660,820,5,(210,190,180)); line(750,762,750,820,5,(210,190,180))
circle(705,791,17,(245,110,155)); poly([(692,802),(718,802),(705,822)],(222,158,84))
line(618,640,660,560,10,(240,72,92)); line(792,640,752,560,10,(240,72,92))
# head
circle(705,442,128,(252,254,255))
ellipse(785,490,42,66,(185,225,250),a=65)
outline_ellipse(705,442,128,128,5,(165,205,235))
# head melt drips
for dx,ln in ((-112,74),(112,92),(-72,46)):
    rrect(705+dx-14,470,705+dx+14,470+ln,14,(240,250,255)); circle(705+dx,482+ln,13,(240,250,255))
# vendor boater hat, tilted
ellipse(688,330,132,34,(250,205,110))
ellipse(688,322,132,34,(255,224,145))
poly([(612,326),(630,252),(752,244),(770,322)],(255,224,145))
poly([(620,306),(764,300),(770,322),(612,326)],(240,72,92))
for x in range(640,760,28): line(x,256,x-4,300,4,(225,180,95))
# face: cool grin, one wink, raised brow
arc(650,420,30,20,math.pi*1.12,math.pi*1.88,9,(35,45,60))   # wink
circle(742,424,15,(35,45,60)); circle(747,418,5,(255,255,255))
arc(742,392,30,16,math.pi*1.15,math.pi*1.85,8,(35,45,60))   # brow
# sunglasses pushed up on forehead? keep eyes readable: shades resting above eyes
# carrot nose pointing left toward customer
poly([(702,448),(578,476),(704,490)],(245,125,35))
line(664,460,662,482,5,(200,85,25)); line(628,468,626,484,5,(200,85,25))
# big grin + tongue
arc(700,478,58,44,0.15,math.pi-0.35,10,(35,45,60))
ellipse(724,522,24,14,(245,120,150))
ellipse(612,492,30,19,(255,150,165),a=175); ellipse(792,488,28,18,(255,150,165),a=175)
# bowtie
poly([(705,572),(648,544),(648,600)],(240,72,92)); poly([(705,572),(762,544),(762,600)],(240,72,92))
circle(705,572,17,(195,40,70))
# buttons peeking above apron
circle(705,612,12,(45,55,70))
# left arm: offering a triple cone toward viewer/cart
line(565,668,468,612,17,(120,78,45))
for fx,fy in ((468,612),(452,596),(446,620),(458,640)):
    line(468,612,fx,fy,9,(120,78,45))
# cone in hand
poly([(404,560),(478,560),(441,668)],(222,158,84))
for yy in (582,606,630): line(418+(yy-560)*0.3,yy,464-(yy-560)*0.3,yy,5,(175,110,55))
circle(441,528,46,(120,220,170)); circle(408,548,30,(120,220,170)); circle(474,548,30,(120,220,170))
circle(441,478,40,(245,110,155)); circle(414,496,26,(245,110,155)); circle(468,496,26,(245,110,155))
circle(441,442,13,(215,35,55)); line(441,442,458,420,5,(70,130,60))
for sx,sy in ((420,470),(462,486),(430,520),(458,540)): circle(sx,sy,5,(255,240,160))
circle(424,462,10,(255,255,255),a=160)
# right arm: thumbs-up, totally fine
line(842,668,928,566,17,(120,78,45))
line(928,566,928,512,13,(120,78,45)); line(928,548,962,528,11,(120,78,45))
line(928,566,958,580,11,(120,78,45)); line(928,566,900,540,11,(120,78,45))
# sweat drops flying + heat waves
for dx,dy,s in ((545,360,24),(560,452,19),(862,352,26),(880,458,20),(620,292,17),(812,282,18)):
    drop(dx,dy,s)
for hx in (548,862):
    pts=[(hx+14*math.sin((y)/24),y) for y in range(560,455,-8)]
    for i in range(len(pts)-1): line(pts[i][0],pts[i][1],pts[i+1][0],pts[i+1][1],7,(245,130,45),a=190)
# drip falling from chin
drop(640,575,17,(170,225,250))

# ---------- foreground props ----------
# beach ball bottom-left
circle(88,962,58,(240,72,92))
ellipse(88,962,36,58,(255,246,230)); ellipse(88,962,15,58,(60,200,190))
outline_ellipse(88,962,58,58,5,(190,45,70)); circle(66,934,10,(255,255,255),a=180)
# bucket bottom-right
poly([(884,902),(962,902),(948,982),(898,982)],(60,170,235))
rrect(876,884,970,908,10,(40,140,210)); arc(923,888,42,34,math.pi,math.tau,7,(40,140,210))
ellipse(923,892,34,10,(250,220,150))
line(962,930,1002,978,11,(245,150,60)); ellipse(1006,986,20,13,(245,150,60))
# (no vignette: flat storybook colour reads cleaner at thumbnail size)

def write_png(path):
    raw = bytearray()
    stride = W*3
    for y in range(H):
        raw.append(0); raw += buf[y*stride:(y+1)*stride]
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag+data) & 0xffffffff)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 6))
    png += chunk(b"IEND", b"")
    d = os.path.dirname(os.path.abspath(path))
    os.makedirs(d, exist_ok=True)
    with open(path, "wb") as f: f.write(png)
    return len(png)

if __name__ == "__main__":
    out = os.environ.get("ENTRY_OUT") or ("/output/entry.png" if os.path.isdir("/output") else "entry.png")
    print(out, write_png(out))
