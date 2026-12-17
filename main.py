import zlib, struct, math, random, os
# Revision: composition re-checked at 1024x1024 before submission.
W = H = 1024
buf = bytearray(W * H * 3)
def setpx(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3; buf[i:i+3] = bytes(c)
def rect(x, y, w, h, c):
    x, y = int(x), int(y)
    for yy in range(max(0, y), min(H, y + int(h))):
        i = (yy * W + max(0, x)) * 3
        n = min(W, x + int(w)) - max(0, x)
        if n > 0: buf[i:i+n*3] = bytes(c) * n
def ell(cx, cy, rx, ry, c):
    for yy in range(int(cy-ry), int(cy+ry)+1):
        if 0 <= yy < H:
            t = (yy-cy)/ry
            if abs(t) <= 1:
                dx = rx * math.sqrt(1-t*t)
                rect(cx-dx, yy, 2*dx, 1, c)
def circ(cx, cy, r, c): ell(cx, cy, r, r, c)
def poly(pts, c):
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys)), int(max(ys))+1):
        xs = []
        for i in range(len(pts)):
            x1, y1 = pts[i]; x2, y2 = pts[(i+1) % len(pts)]
            if (y1 <= yy < y2) or (y2 <= yy < y1):
                xs.append(x1 + (yy-y1)*(x2-x1)/(y2-y1))
        xs.sort()
        for i in range(0, len(xs)-1, 2): rect(xs[i], yy, xs[i+1]-xs[i], 1, c)
def line(x1, y1, x2, y2, w, c):
    steps = max(1, int(math.hypot(x2-x1, y2-y1)))
    for i in range(steps+1):
        t = i/steps; circ(x1+(x2-x1)*t, y1+(y2-y1)*t, w/2, c)
def arc(cx, cy, rx, ry, a0, a1, w, c):
    steps = 120; prev = None
    for i in range(steps+1):
        a = math.radians(a0 + (a1-a0)*i/steps)
        p = (cx+rx*math.cos(a), cy+ry*math.sin(a))
        if prev: line(prev[0], prev[1], p[0], p[1], w, c)
        prev = p
def save(path):
    raw = b''.join(b'\x00' + bytes(buf[y*W*3:(y+1)*W*3]) for y in range(H))
    def chunk(t, d): return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t+d) & 0xffffffff)
    png = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0))
    png += chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b'')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'wb').write(png)

# crisp 5x7 block font (only the letters the patch needs)
FONT = {
 'N': ["10001","11001","10101","10011","10001","10001","10001"],
 'I': ["01110","00100","00100","00100","00100","00100","01110"],
 'G': ["01110","10001","10000","10111","10001","10001","01111"],
 'H': ["10001","10001","10001","11111","10001","10001","10001"],
 'T': ["11111","00100","00100","00100","00100","00100","00100"],
 'S': ["01111","10000","10000","01110","00001","00001","11110"],
 'F': ["11111","10000","10000","11110","10000","10000","10000"],
 'A': ["01110","10001","10001","11111","10001","10001","10001"],
 'O': ["01110","10001","10001","10001","10001","10001","01110"],
 'P': ["11110","10001","10001","11110","10000","10000","10000"],
 'E': ["11111","10000","10000","11110","10000","10000","11111"],
 'R': ["11110","10001","10001","11110","10100","10010","10001"],
 ' ': ["00000"]*7,
}
def text(s, cx, y, scale, c, gap=12):
    w = len(s)*(5*scale+gap)-gap
    x = cx - w//2
    for ch in s:
        for r, row in enumerate(FONT[ch]):
            for col, bit in enumerate(row):
                if bit == '1': rect(x+col*scale, y+r*scale, scale, scale, c)
        x += 5*scale+gap

NAVY=(18,34,74); DNAVY=(10,20,48); ORANGE=(240,116,36); CREAM=(250,234,196)
GOLD=(248,190,72); TEAL=(64,178,178); BG=(238,226,200)

rect(0,0,W,H,BG)
# faint backdrop stars outside the patch
rnd = random.Random(4)
for _ in range(70):
    x, y = rnd.randint(8,1016), rnd.randint(8,1016)
    if math.hypot(x-512, y-512) > 492: circ(x, y, 3, (206,188,150))
# patch: layered rings
circ(512,512,488,DNAVY); circ(512,512,474,ORANGE); circ(512,512,438,CREAM)
circ(512,512,420,NAVY)
# stitched dashed ring
for i in range(72):
    a = math.radians(i*5)
    if i % 2 == 0:
        circ(512+456*math.cos(a), 512+456*math.sin(a), 6, CREAM)
# inner starfield
for _ in range(150):
    a = rnd.uniform(0, 2*math.pi); r = 408*math.sqrt(rnd.uniform(0,1))
    x, y = 512+r*math.cos(a), 512+r*math.sin(a)
    if 300 < y < 724:  # keep the lettering bands clear
        circ(x, y, rnd.choice([2,2,3,4]), CREAM if rnd.random()<0.7 else GOLD)
# a few four-point sparkle stars
for x,y,s in [(238,452,20),(796,420,24),(700,640,16),(300,650,15),(828,590,14)]:
    poly([(x,y-s),(x+s//4,y-s//4),(x+s,y),(x+s//4,y+s//4),(x,y+s),(x-s//4,y+s//4),(x-s,y),(x-s//4,y-s//4)],GOLD)
# crescent moon (upper left of centre scene)
circ(300,470,74,GOLD); circ(336,448,64,NAVY)
circ(282,442,10,(226,164,52)); circ(268,500,7,(226,164,52))
# orbit arc sweeping across, dashed
for i in range(60):
    a = math.radians(165 - i*2.6)
    x, y = 512+330*math.cos(a), 540+150*math.sin(a)
    if i % 3 != 2: circ(x, y, 7, ORANGE)
# little rocket riding the arc (upper right), tilted
poly([(724,352),(786,300),(800,382),(748,412)],CREAM)          # body
poly([(786,300),(822,268),(800,382)],ORANGE)                    # nose
poly([(724,352),(676,392),(736,404)],ORANGE)                    # fin
poly([(748,412),(736,464),(786,420)],ORANGE)                    # fin
circ(766,356,17,NAVY); circ(766,356,11,TEAL)                    # porthole
poly([(700,410),(652,462),(716,448)],GOLD)                       # flame
poly([(706,420),(676,452),(714,442)],ORANGE)
# distant planet with ring (lower right)
circ(768,668,40,TEAL); circ(752,652,11,(96,204,198)); circ(784,682,8,(40,140,140))
arc(768,668,74,22,-12,168,9,GOLD)
# operator robot silhouette (centre): helmet, visor, shoulders
poly([(372,724),(402,624),(622,624),(652,724)],DNAVY)          # shoulders/torso
poly([(372,724),(402,624),(622,624),(652,724)],(26,48,96))
circ(512,540,118,CREAM); circ(512,540,118,CREAM)                # helmet shell
circ(512,540,104,(250,240,214))
ell(512,548,82,72,NAVY)                                         # visor
ell(482,516,30,18,TEAL)                                         # visor glint
circ(478,556,13,GOLD); circ(546,556,13,GOLD)                    # glowing eyes
arc(512,574,34,22,25,155,8,GOLD)                                # smile
line(512,428,512,386,10,CREAM); circ(512,374,16,ORANGE); circ(506,368,5,CREAM)  # antenna
circ(398,548,20,ORANGE); circ(626,548,20,ORANGE)                # ear caps
# chest panel lights + stripe
rect(452,664,120,16,ORANGE)
for i,col in enumerate([TEAL,GOLD,ORANGE]): circ(478+i*34,706,10,col)
# lettering bands, clipped to the inner circle chord
def band(y0, y1, c):
    for yy in range(y0, y1):
        dx = math.sqrt(max(0, 420*420-(yy-512)**2))
        rect(512-dx, yy, 2*dx, 1, c)
band(150,252,ORANGE); band(772,874,ORANGE)
band(150,160,CREAM); band(242,252,CREAM); band(772,782,CREAM); band(864,874,CREAM)
text("NIGHT SHIFT", 512, 176, 7, DNAVY, gap=8)
text("AI OPERATOR", 512, 798, 7, DNAVY, gap=8)
# small stars flanking the bottom lettering
for x in (196,828):
    poly([(x,800),(x+7,817),(x+24,823),(x+7,829),(x,846),(x-7,829),(x-24,823),(x-7,817)],CREAM)
save('/output/entry.png')
