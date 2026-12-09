import math, os, random, subprocess, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_video import F, ease, W, H, FPS, TIMELINE, make_bg, render_frame, SKIN

K = 2  # draw at 2x for zooming
CREAM = (255, 245, 235)

def rt(d, xy, s, size, fill, w=900, anchor='ma'):
    d.text((xy[0] * K, xy[1] * K), s, font=F(size * K, w), fill=fill, direction='rtl', anchor=anchor)

def R(*v):
    return tuple(x * K for x in v)

# ---------------- exterior ----------------
def palm(d, x, y, h, t):
    for i in range(12):
        yy = y - i * h / 12
        d.ellipse(R(x - 9 + math.sin(i) * 2, yy - 6, x + 9 + math.sin(i) * 2, yy + 6), fill=(150, 110, 70))
    top = (x, y - h)
    for a in range(0, 360, 40):
        ang = math.radians(a + math.sin(t * 1.5 + a) * 4)
        ex = top[0] + math.cos(ang) * 70; ey = top[1] + math.sin(ang) * 30 + 25
        d.line(R(top[0], top[1], (top[0] + ex) / 2, min(top[1], ey) - 18, ex, ey), fill=(70, 150, 80), width=14 * K, joint='curve')

def exterior(t):
    img = Image.new('RGB', (W * K, H * K))
    d = ImageDraw.Draw(img)
    for y in range(H):
        k = y / H
        d.rectangle(R(0, y, W, y + 1), fill=(int(120 + 100 * k), int(180 + 50 * k), int(240 - 10 * k)))
    d.ellipse(R(1060, 60, 1150, 150), fill=(255, 224, 120))
    for i, (cx, cy) in enumerate([(200, 110), (520, 70), (900, 130)]):
        x = cx + t * 8 * (i + 1)
        d.ellipse(R(x, cy, x + 120, cy + 40), fill='white'); d.ellipse(R(x + 30, cy - 22, x + 100, cy + 28), fill='white')
    # ground
    d.rectangle(R(0, 560, W, H), fill=(200, 180, 140))
    d.polygon(R(560, 560, 720, 560, 900, H, 380, H), fill=(225, 210, 175))
    d.rectangle(R(0, 545, W, 565), fill=(110, 170, 90))
    # building
    BX0, BX1, BY0 = 170, 1110, 220
    d.rectangle(R(BX0, BY0, BX1, 560), fill=(222, 196, 150))
    d.rectangle(R(BX0 - 10, BY0 - 18, BX1 + 10, BY0), fill=(190, 160, 115))
    for row in range(2):
        for i in range(10):
            x = BX0 + 30 + i * 92
            if 545 < x + 30 < 735: continue
            y0 = BY0 + 50 + row * 150
            d.rectangle(R(x, y0 + 30, x + 56, y0 + 110), fill=(80, 110, 140))
            d.pieslice(R(x, y0, x + 56, y0 + 60), 180, 360, fill=(80, 110, 140))
            d.line(R(x + 28, y0 + 4, x + 28, y0 + 110), fill=(200, 175, 130), width=4 * K)
    # entrance arch
    d.rectangle(R(540, 330, 740, 560), fill=(200, 170, 120))
    d.pieslice(R(540, 240, 740, 420), 180, 360, fill=(200, 170, 120))
    d.rectangle(R(570, 370, 710, 560), fill=(60, 70, 90))
    d.pieslice(R(570, 300, 710, 440), 180, 360, fill=(60, 70, 90))
    d.line(R(640, 330, 640, 560), fill=(140, 120, 90), width=4 * K)
    # sign
    d.rounded_rectangle(R(330, 100, 950, 218), 14 * K, fill=(30, 70, 120), outline=(240, 210, 120), width=4 * K)
    rt(d, (640, 96), 'كلية العلوم', 44, (255, 235, 170))
    rt(d, (640, 180), 'الجامعة المستنصرية', 22, 'white', 700)
    palm(d, 90, 560, 300, t); palm(d, 1190, 560, 280, t + 1); palm(d, 1260, 560, 220, t + 2)
    # walking students
    for i, (sx, sp, c) in enumerate([(380, 40, (60, 130, 200)), (950, -35, (200, 80, 110))]):
        x = sx + sp * t; y = 640 - i * 30
        bob = abs(math.sin(t * 6 + i)) * 4
        d.rounded_rectangle(R(x - 14, y - 60 - bob, x + 14, y - 10 - bob), 8 * K, fill=c)
        d.ellipse(R(x - 12, y - 86 - bob, x + 12, y - 62 - bob), fill=SKIN if i == 0 else c)
        if i == 1: d.ellipse(R(x - 8, y - 80 - bob, x + 8, y - 66 - bob), fill=SKIN)
        lg = math.sin(t * 6 + i) * 8
        d.line(R(x - 6, y - 12 - bob, x - 6 + lg, y + 14), fill=(50, 50, 70), width=7 * K)
        d.line(R(x + 6, y - 12 - bob, x + 6 - lg, y + 14), fill=(50, 50, 70), width=7 * K)
    return img


def sky(d):
    for y in range(H):
        k = y / H
        d.rectangle(R(0, y, W, y + 1), fill=(int(120 + 100 * k), int(180 + 50 * k), int(240 - 10 * k)))

def gate(t):
    img = Image.new('RGB', (W * K, H * K)); d = ImageDraw.Draw(img)
    sky(d)
    d.ellipse(R(1060, 60, 1150, 150), fill=(255, 224, 120))
    for i, (cx, cy) in enumerate([(150, 90), (760, 60)]):
        x = cx + t * 10 * (i + 1)
        d.ellipse(R(x, cy, x + 120, cy + 40), fill='white'); d.ellipse(R(x + 30, cy - 22, x + 100, cy + 28), fill='white')
    # campus beyond
    d.rectangle(R(0, 470, W, H), fill=(110, 170, 90))
    for x, w_, h_, c in [(80, 220, 140, (215, 190, 150)), (900, 260, 170, (205, 185, 150)), (470, 340, 110, (225, 200, 160))]:
        d.rectangle(R(x, 470 - h_, x + w_, 470), fill=c)
        for wx in range(x + 15, x + w_ - 20, 34):
            for wy in range(470 - h_ + 18, 455, 36):
                d.rectangle(R(wx, wy, wx + 16, wy + 20), fill=(90, 120, 150))
    palm(d, 380, 480, 200, t); palm(d, 900, 480, 210, t + 1)
    d.polygon(R(560, 470, 720, 470, 980, H, 300, H), fill=(120, 120, 128))
    d.rectangle(R(0, 520, W, H), fill=(200, 180, 140))
    d.polygon(R(520, 520, 760, 520, 980, H, 300, H), fill=(110, 110, 118))
    for i in range(4):
        y = 540 + i * 50
        d.rectangle(R(634, y, 646, y + 26), fill=(240, 240, 240))
    # fence
    for x in list(range(0, 360, 26)) + list(range(920, W + 26, 26)):
        d.rectangle(R(x, 420, x + 8, 560), fill=(60, 70, 85))
    d.rectangle(R(0, 430, 360, 440), fill=(60, 70, 85)); d.rectangle(R(920, 430, W, 440), fill=(60, 70, 85))
    # pillars + top
    for x in (330, 870):
        d.rectangle(R(x, 200, x + 80, 600), fill=(225, 200, 155), outline=(180, 150, 110), width=4 * K)
        d.rectangle(R(x - 10, 180, x + 90, 210), fill=(190, 160, 115))
    d.rectangle(R(330, 140, 950, 266), fill=(30, 70, 120), outline=(240, 210, 120), width=5 * K)
    d.polygon(R(320, 140, 960, 140, 900, 100, 380, 100), fill=(190, 160, 115))
    rt(d, (640, 136), 'الجامعة المستنصرية', 52, (255, 235, 170))
    rt(d, (640, 230), 'أهلاً وسهلاً', 18, 'white', 700)
    # open gate leaves
    for side in (-1, 1):
        x0 = 410 if side < 0 else 870
        for k in range(5):
            x = x0 + side * -1 * 0 + (k * 14 if side < 0 else -k * 14)
            d.rectangle(R(x, 330, x + 5, 590), fill=(70, 80, 95))
        d.rectangle(R(min(x0, x0 + (70 if side < 0 else -70)), 330, max(x0, x0 + (70 if side < 0 else -70)), 340), fill=(70, 80, 95))
    for i, (sx, sp, c) in enumerate([(560, 18, (60, 130, 200)), (760, -14, (200, 80, 110))]):
        x = sx + sp * t; y = 690 - i * 20; bob = abs(math.sin(t * 6 + i)) * 4
        d.rounded_rectangle(R(x - 16, y - 70 - bob, x + 16, y - 12 - bob), 8 * K, fill=c)
        d.ellipse(R(x - 13, y - 98 - bob, x + 13, y - 72 - bob), fill=SKIN if i == 0 else c)
        if i == 1: d.ellipse(R(x - 8, y - 92 - bob, x + 8, y - 76 - bob), fill=SKIN)
        lg = math.sin(t * 6 + i) * 8
        d.line(R(x - 6, y - 14 - bob, x - 6 + lg, y + 14), fill=(50, 50, 70), width=7 * K)
        d.line(R(x + 6, y - 14 - bob, x + 6 - lg, y + 14), fill=(50, 50, 70), width=7 * K)
    return img

def corridor(t):
    img = Image.new('RGB', (W * K, H * K)); d = ImageDraw.Draw(img)
    vx0, vy0, vx1, vy1 = 500, 200, 780, 460   # end wall
    d.polygon(R(0, 0, W, 0, vx1, vy0, vx0, vy0), fill=(245, 243, 238))
    d.polygon(R(0, 0, vx0, vy0, vx0, vy1, 0, H), fill=(226, 232, 238))
    d.polygon(R(W, 0, vx1, vy0, vx1, vy1, W, H), fill=(226, 232, 238))
    d.polygon(R(0, H, vx0, vy1, vx1, vy1, W, H), fill=(200, 205, 210))
    for i in range(1, 7):
        f = i / 7
        y = vy1 + (H - vy1) * f ** 1.6
        x0 = vx0 - vx0 * f ** 1.6; x1 = vx1 + (W - vx1) * f ** 1.6
        d.line(R(x0, y, x1, y), fill=(185, 190, 196), width=2 * K)
    d.rectangle(R(vx0, vy0, vx1, vy1), fill=(236, 240, 245))
    # lights
    for f in (0.25, 0.55, 0.85):
        y = vy0 * (1 - f ** 1.4); cx = 640; hw = 30 + 120 * f ** 1.4
        d.rectangle(R(cx - hw, y, cx + hw, y + 6 + 10 * f), fill=(255, 255, 235))
    # side doors = labs
    LABS = {(-1, 0.35): ('الذكاء الاصطناعي', (60, 110, 220)), (1, 0.35): ('الأمن السيبراني', (200, 60, 80)),
            (-1, 0.7): ('Multimedia', (130, 80, 190)), (1, 0.7): ('الشبكات', (40, 150, 110))}
    signs = []
    for side in (-1, 1):
        for f in (0.7, 0.35):
            g = 1 - f
            xa = (vx0 * (1 - g) if side < 0 else W - (W - vx1) * (1 - g))
            xb = (vx0 * (1 - g * 0.75) if side < 0 else W - (W - vx1) * (1 - g * 0.75))
            top_a = vy0 * (1 - g); bot_a = vy1 + (H - vy1) * g
            ya0 = top_a + (bot_a - top_a) * 0.3; ya1 = bot_a - 6 * g
            yb0 = vy0 * (1 - g * 0.75) + (vy1 + (H - vy1) * g * 0.75 - vy0 * (1 - g * 0.75)) * 0.3
            yb1 = vy1 + (H - vy1) * g * 0.75
            d.polygon(R(xa, ya0, xb, yb0, xb, yb1, xa, ya1), fill=(150, 105, 70))
            d.polygon(R(xa + (xb - xa) * 0.12, ya0 + 8 * g, xb - (xb - xa) * 0.12, yb0 + 6 * g, xb - (xb - xa) * 0.12, yb0 + (yb1 - yb0) * 0.35, xa + (xb - xa) * 0.12, ya0 + (ya1 - ya0) * 0.35), fill=(200, 225, 245))
            lab, col = LABS[(side, f)]
            sc = 0.62 + 0.6 * g
            cx = (xa + xb) / 2 + (-side * 85 if f == 0.7 else side * 10)
            cy = min(ya0, yb0) - 44 * sc - 8
            signs.append((sc, cx, cy, lab, col))
    for sc, cx, cy, lab, col in sorted(signs):
        w2, h2 = 118 * sc, 44 * sc
        d.rounded_rectangle(R(cx - w2, cy - h2, cx + w2, cy + h2), int(10 * sc * K), fill='white', outline=col, width=max(2, int(4 * sc * K)))
        d.rectangle(R(cx - w2 + 4 * sc, cy - h2 + 4 * sc, cx + w2 - 4 * sc, cy - h2 + 28 * sc), fill=col)
        rt(d, (cx, cy - h2 - 1 * sc), 'مختبر', max(8, 16 * sc), 'white', 900)
        fs = 22 if lab != 'Multimedia' else 24
        rt(d, (cx, cy - h2 + 30 * sc), lab, max(8, fs * sc), col, 900)
    # end door
    d.rectangle(R(590, 300, 690, 460), fill=(150, 105, 70))
    d.ellipse(R(672, 380, 680, 388), fill=(230, 200, 90))
    d.rounded_rectangle(R(586, 268, 694, 294), 6 * K, fill=(30, 70, 120))
    rt(d, (640, 267), 'قاعة الدرس', 15, 'white')
    # hanging department sign
    sw_ = math.sin(t * 2) * 2
    d.line(R(520, 0, 520, 34), fill=(120, 120, 130), width=3 * K); d.line(R(760, 0, 760, 34), fill=(120, 120, 130), width=3 * K)
    d.rounded_rectangle(R(420 + sw_, 34, 860 + sw_, 140), 16 * K, fill=(30, 70, 120), outline=(240, 210, 120), width=4 * K)
    rt(d, (640 + sw_, 30), 'قسم علوم الحاسوب', 38, (255, 235, 170))
    rt(d, (640 + sw_, 106), 'كلية العلوم', 16, 'white', 700)
    return img

# ---------------- classroom ----------------
SCR = (430, 92, 850, 328)   # 16:9 screen in 1280 space (420 x 236.25)
SCR = (430, 92, 850, 92 + 420 * 9 / 16)

def room_bg(screen_img):
    img = Image.new('RGB', (W * K, H * K))
    d = ImageDraw.Draw(img)
    d.rectangle(R(0, 0, W, H), fill=(236, 228, 214))
    d.polygon(R(0, 0, 220, 60, 220, 470, 0, 720), fill=(222, 212, 196))      # left wall
    d.polygon(R(W, 0, 1060, 60, 1060, 470, W, 720), fill=(222, 212, 196))    # right wall
    d.polygon(R(0, 0, W, 0, 1060, 60, 220, 60), fill=(245, 242, 236))        # ceiling
    d.polygon(R(220, 470, 1060, 470, W, 720, 0, 720), fill=(170, 135, 100))   # floor
    for i in range(8):
        x = 220 + i * 120
        d.line(R(x, 470, 640 + (x - 640) * 2.2, 720), fill=(155, 120, 88), width=2 * K)
    # windows on left wall
    for i in range(2):
        x0 = 40 + i * 95
        d.polygon(R(x0, 140 + i * 18, x0 + 70, 160 + i * 18, x0 + 70, 330 - i * 10, x0, 360 - i * 18), fill=(170, 210, 240), outline=(240, 240, 240))
    # door right wall
    d.polygon(R(1110, 150, 1190, 120, 1190, 560, 1110, 510), fill=(140, 100, 70))
    # ceiling lights
    for x in (420, 640, 860):
        d.rectangle(R(x - 60, 22, x + 60, 32), fill=(255, 255, 240))
    # projector beam
    beam = Image.new('RGBA', img.size, (0, 0, 0, 0))
    bd = ImageDraw.Draw(beam)
    bd.polygon(R(640, 30, SCR[0], SCR[1], SCR[0], SCR[3], 640, 30), fill=(255, 255, 230, 18))
    bd.polygon(R(640, 30, SCR[2], SCR[1], SCR[2], SCR[3], 640, 30), fill=(255, 255, 230, 18))
    # whiteboard + screen
    d.rectangle(R(SCR[0] - 120, SCR[1] - 10, SCR[2] + 120, SCR[3] + 30), fill=(250, 250, 250), outline=(170, 170, 175), width=4 * K)
    d.rectangle(R(SCR[0] - 120, SCR[3] + 30, SCR[2] + 120, SCR[3] + 40), fill=(170, 170, 175))
    d.text(R(SCR[0] - 100, SCR[1] + 20), 'f(x) = σ(Wx+b)', font=F(14 * K, 700), fill=(40, 90, 170))
    d.text(R(SCR[2] + 20, SCR[1] + 30), 'IoU > 0.5', font=F(14 * K, 700), fill=(200, 60, 60))
    d.rectangle(R(SCR[0] - 6, SCR[1] - 6, SCR[2] + 6, SCR[3] + 6), fill=(40, 40, 45))
    sw, sh = int((SCR[2] - SCR[0]) * K), int((SCR[3] - SCR[1]) * K)
    img.paste(screen_img.resize((sw, sh), Image.LANCZOS), (int(SCR[0] * K), int(SCR[1] * K)))
    # top label
    d.rounded_rectangle(R(470, 40, 810, 76), 10 * K, fill=(30, 70, 120))
    rt(d, (640, 41), 'قسم علوم الحاسوب • قاعة الدرس', 20, 'white')
    # lecturer desk
    d.rectangle(R(240, 400, 380, 480), fill=(120, 85, 60))
    d.rectangle(R(250, 388, 330, 400), fill=(60, 60, 70))   # laptop
    d.polygon(R(255, 388, 325, 388, 318, 350, 262, 350), fill=(80, 80, 95))
    img = Image.alpha_composite(img.convert('RGBA'), beam).convert('RGB')
    return img

PAL = [(60, 130, 200), (200, 80, 110), (80, 160, 120), (230, 160, 60), (120, 100, 180), (70, 80, 100), (190, 120, 90)]

def student(d, cx, by, s, seed, t):
    rnd = random.Random(seed)
    c = PAL[rnd.randrange(len(PAL))]
    girl = rnd.random() < 0.5
    bob = math.sin(t * rnd.uniform(1.5, 2.5) + seed) * 2 * s
    turn = math.sin(t * 0.8 + seed * 2) * 6 * s if rnd.random() < 0.4 else 0
    d.rounded_rectangle(R(cx - 48 * s, by - 70 * s + bob, cx + 48 * s, by + 10 * s), int(26 * s * K), fill=c)
    hx, hy = cx + turn, by - 98 * s + bob
    if girl:
        hc = PAL[(seed * 3) % len(PAL)] if seed % 3 else (40, 40, 50)
        d.ellipse(R(hx - 36 * s, hy - 40 * s, hx + 36 * s, hy + 38 * s), fill=hc)
        d.polygon(R(hx - 36 * s, hy, hx + 36 * s, hy, hx + 44 * s, hy + 58 * s, hx - 44 * s, hy + 58 * s), fill=hc)
    else:
        d.rectangle(R(hx - 12 * s, hy + 20 * s, hx + 12 * s, hy + 40 * s), fill=SKIN)
        d.ellipse(R(hx - 32 * s, hy - 34 * s, hx + 32 * s, hy + 34 * s), fill=SKIN)
        d.chord(R(hx - 34 * s, hy - 38 * s, hx + 34 * s, hy + 34 * s), 160, 380, fill=(35, 30, 30))
        d.ellipse(R(hx - 40 * s, hy - 6 * s, hx - 28 * s, hy + 12 * s), fill=SKIN)
        d.ellipse(R(hx + 28 * s, hy - 6 * s, hx + 40 * s, hy + 12 * s), fill=SKIN)

ROWS = [  # (desk y, scale, n, depth exponent)
    (455, 0.42, 7, 1.10),
    (530, 0.62, 5, 1.35),
    (660, 0.95, 4, 1.75),
]

def row_layer(i, t):
    y, s, n, _ = ROWS[i]
    img = Image.new('RGBA', (W * K, H * K), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    span = 1280 * (0.55 + 0.45 * s)
    xs = [640 - span / 2 + span * (j + 0.5) / n for j in range(n)]
    d.rounded_rectangle(R(640 - span / 2 - 20, y - 28 * s, 640 + span / 2 + 20, y + 10 * s), int(8 * K), fill=(150, 110, 75))
    d.rectangle(R(640 - span / 2 - 20, y + 10 * s, 640 + span / 2 + 20, y + 60 * s), fill=(125, 90, 60))
    for j, x in enumerate(xs[::2]):
        d.rectangle(R(x - 20 * s, y - 40 * s, x + 20 * s, y - 28 * s), fill=(245, 245, 250))
    for j, x in enumerate(xs):
        if i == 2 and 560 < x < 720: continue
        student(d, x + ((j * 37) % 20 - 10) * s, y + 75 * s, s, i * 10 + j, t)
    return img

def zoom_crop(layer, z, cx, cy):
    w, h = W * K / z, H * K / z
    x0 = cx * K - w / 2; y0 = cy * K - h / 2
    return layer.transform((W, H), Image.EXTENT, (x0, y0, x0 + w, y0 + h), Image.BILINEAR)

def main(out):
    name, L, dur = TIMELINE[0]
    screen = render_frame(make_bg(), name, L, dur, 3.0, 3.0)
    room = room_bg(screen)
    SEGS = [(gate, 3.4, 1.0, 1.9, (640, 470)), (exterior, 3.4, 1.0, 2.1, (640, 430)), (corridor, 4.6, 1.0, 3.4, (640, 370))]
    T1 = sum(x[1] for x in SEGS); T2 = 7.5
    n = int((T1 + T2) * FPS)
    tmp = out.replace('.mp4', '.tmp.mp4')
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    zend = W / (SCR[2] - SCR[0])
    scx, scy = (SCR[0] + SCR[2]) / 2, (SCR[1] + SCR[3]) / 2
    for f in range(n):
        t = f / FPS
        if t < T1:
            a = 0
            for k_, (fn, dd, z0, z1, (tx, ty)) in enumerate(SEGS):
                if t < a + dd: break
                a += dd
            u = t - a; q = ease(u / dd) ** 1.3
            z = z0 * (z1 / z0) ** q
            frame = zoom_crop(fn(t), z, 640 + (tx - 640) * q, 360 + (ty - 360) * q).convert('RGB')
            if k_ == 0 and u < 0.4: frame = Image.blend(Image.new('RGB', (W, H), 'black'), frame, u / 0.4)
            if k_ > 0 and u < 0.3: frame = Image.blend(Image.new('RGB', (W, H), 'white'), frame, u / 0.3)
            if u > dd - 0.3: frame = Image.blend(frame, Image.new('RGB', (W, H), 'white'), (u - (dd - 0.3)) / 0.3)
        else:
            u = t - T1
            q = ease((u - 2.0) / 4.6)
            z = zend ** q
            cx = 640 + (scx - 640) * q; cy = 360 + (scy - 360) * q
            frame = zoom_crop(room, z, cx, cy).convert('RGBA')
            for i in range(3):
                zr = z ** ROWS[i][3]
                if zr > 6: continue
                frame.alpha_composite(zoom_crop(row_layer(i, t), zr, cx, cy))
            frame = frame.convert('RGB')
            if u < 0.35: frame = Image.blend(Image.new('RGB', (W, H), 'white'), frame, u / 0.35)
            if u > T2 - 0.6: frame = Image.blend(frame, Image.new('RGB', (W, H), CREAM), min(1, (u - (T2 - 0.6)) / 0.6))
            elif u < 2.2:
                d = ImageDraw.Draw(frame)
        p.stdin.write(frame.tobytes())
    p.stdin.close(); p.wait()
    if p.returncode == 0: os.replace(tmp, out)

if __name__ == '__main__':
    if sys.argv[1] == 'still':
        t = float(sys.argv[2])
        name, L, dur = TIMELINE[0]
        if len(sys.argv) > 4:
            {'gate': gate, 'college': exterior, 'corridor': corridor}[sys.argv[4]](t).resize((W, H)).save(sys.argv[3])
        else:
            room = room_bg(render_frame(make_bg(), name, L, dur, 3.0, 3.0))
            fr = zoom_crop(room, 1, 640, 360).convert('RGBA')
            for i in range(3): fr.alpha_composite(zoom_crop(row_layer(i, t), 1, 640, 360))
            fr.convert('RGB').save(sys.argv[3])
    else:
        main(sys.argv[1])
