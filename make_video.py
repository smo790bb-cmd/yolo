import math, os, random, subprocess, sys, json
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1280, 720, 30
FD = 'fonts/'
_fc = {}
def F(size, w=700):
    k = (size, w)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(f'{FD}cairo{w}.ttf', size)
    return _fc[k]

def ease(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def pop(x):  # overshoot 0..1
    x = max(0.0, min(1.0, x))
    return 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2 if x < 1 else 1

def rtext(d, xy, s, size, fill, w=700, anchor='ma'):
    d.text(xy, s, font=F(size, w), fill=fill, direction='rtl', anchor=anchor)

# ---------------- script ----------------
S, R = 'ahmed', 'robo'
SCENES = [
 ('intro', [(S, 'روبو! دا أسمع هواية عن شي اسمه YOLO… شنو هو؟'),
            (R, 'سؤال حلو يا أحمد! خلي أشرحلك من البداية.')]),
 ('meaning', [(R, 'YOLO اختصار لـ You Only Look Once، يعني: تباوع مرة وحدة بس.'),
              (S, 'شلون يعني مرة وحدة؟'),
              (R, 'هي خوارزمية ذكاء اصطناعي تكشف الأشياء بالصورة: شنو هي، ووين مكانها.')]),
 ('how', [(R, 'أول شي تقسم الصورة لشبكة مربعات صغيرة.'),
          (R, 'كل مربع يتوقع إذا بيه شي، ويرسم حوله صندوق ويكتب اسمه ونسبة الثقة.'),
          (S, 'يعني تشوف السيارة والشخص بنفس اللحظة؟'),
          (R, 'بالضبط! كلشي بنظرة وحدة، مو قطعة قطعة.')]),
 ('speed', [(S, 'وهاي ليش مهمة؟'),
            (R, 'لأنها سريعة كلش، تحلل عشرات الصور بالثانية، فتشتغل على الفيديو المباشر.')]),
 ('uses', [(S, 'زين، وين يستخدم؟'),
           (R, 'بالسيارات الذاتية القيادة، كاميرات الأمن، الطب، المتاجر، الزراعة، وحتى الرياضة.')]),
 ('drone', [(S, 'وهسه الأهم… الطائرات المسيّرة!'),
            (R, 'هاي أحلى دراسة حالة. خلينا نطير ونشوف الدنيا من فوك!')]),
 ('aerial', [(R, 'الدرون تصوّر من الجو، وYOLO يحلل كل لقطة ويحدد الأشخاص والسيارات بصناديق.'),
             (S, 'واو! يعني الدرون صارت تفهم شنو دتشوف؟'),
             (R, 'إي، وتنبّه فوراً بدون ما ننتظر واحد يراجع الفيديو ساعات.')]),
 ('droneuses', [(S, 'وشنو الفايدة العملية؟'),
                (R, 'البحث عن المفقودين، فحص المحاصيل، فحص أبراج الكهرباء والجسور، ومراقبة الزحام.')]),
 ('challenges', [(S, 'أكيد أكو صعوبات؟'),
                 (R, 'إي، الأشياء من فوك تبين صغيرة كلش، ومعالج الدرون وبطاريتها محدودين.'),
                 (R, 'فيستخدمون نسخ خفيفة من YOLO، ويدرّبوها على صور جوية.')]),
 ('outro', [(S, 'يعني الخلاصة: YOLO يشوف مرة وحدة، يكشف بسرعة، ويخلي الدرون أذكى!'),
            (R, 'بالضبط! شكراً لمتابعتكم.')]),
 ('credits', []),
]

def line_dur(text):
    return max(2.2, 0.36 * len(text.split()) + 1.3)

PRE, GAP, POST = 0.7, 0.35, 1.0
TIMELINE = []
for name, lines in SCENES:
    t = PRE; ls = []
    for sp, tx in lines:
        d = line_dur(tx); ls.append((sp, tx, t, t + d)); t += d + GAP
    TIMELINE.append((name, ls, (t - GAP + POST) if ls else 5.0))

# ---------------- characters ----------------
SKIN = (244, 201, 160)
def talk_open(t):
    return abs(math.sin(t * 17)) * 0.7 + abs(math.sin(t * 7.3)) * 0.3

def draw_ahmed(d, cx, by, t, talking):
    bob = math.sin(t * 2.0) * 4 + (math.sin(t * 9) * 2 if talking else 0)
    y = by + bob
    d.ellipse((cx - 80, by - 12, cx + 80, by + 10), fill=(0, 0, 0, 40))
    # legs
    d.rounded_rectangle((cx - 40, y - 70, cx - 14, y), 10, fill=(60, 64, 100))
    d.rounded_rectangle((cx + 14, y - 70, cx + 40, y), 10, fill=(60, 64, 100))
    # dress
    d.rounded_rectangle((cx - 58, y - 232, cx + 58, y - 80), 26, fill=(38, 150, 170))
    d.rectangle((cx - 50, y - 95, cx + 50, y - 62), fill=(50, 60, 95))
    d.polygon([(cx - 14, y - 232), (cx + 14, y - 232), (cx, y - 212)], fill='white')
    d.rectangle((cx - 12, y - 250, cx + 12, y - 225), fill=SKIN)
    # arms
    sh = (cx + 60, y - 200)
    ang = (-0.8 + math.sin(t * 6) * 0.35) if talking else (1.25 + math.sin(t * 1.5) * 0.05)
    hx, hy = sh[0] + math.cos(ang) * 95, sh[1] + math.sin(ang) * 95
    d.line((sh, (hx, hy)), fill=(38, 150, 170), width=26)
    d.ellipse((hx - 15, hy - 15, hx + 15, hy + 15), fill=SKIN)
    d.line(((cx - 60, y - 200), (cx - 78, y - 110)), fill=(38, 150, 170), width=26)
    d.ellipse((cx - 93, y - 125, cx - 63, y - 95), fill=SKIN)
    # hair back + ponytail
    hy0 = y - 305
    sw = math.sin(t * 3) * 6
    d.ellipse((cx - 64, hy0 - 60, cx + 66, hy0 + 30), fill=(35, 30, 30))
    # face
    d.ellipse((cx - 58, hy0 - 52, cx + 62, hy0 + 64), fill=SKIN)
    d.chord((cx - 62, hy0 - 64, cx + 68, hy0 + 6), 180, 360, fill=(35, 30, 30))
    d.ellipse((cx - 66, hy0 + 4, cx - 50, hy0 + 26), fill=SKIN)
    d.ellipse((cx - 70, hy0 - 22, cx - 40, hy0 + 18), fill=(244, 160, 160, 0))
    blink = (t % 3.4) < 0.13
    for ex in (cx - 4, cx + 36):
        if blink:
            d.line((ex - 9, hy0 + 8, ex + 9, hy0 + 8), fill=(40, 30, 30), width=4)
        else:
            d.ellipse((ex - 10, hy0 - 6, ex + 10, hy0 + 18), fill='white')
            d.ellipse((ex - 3, hy0, ex + 9, hy0 + 14), fill=(40, 30, 30))
    mx, my = cx + 18, hy0 + 40
    if talking:
        o = talk_open(t) * 16 + 3
        d.ellipse((mx - 11, my - 3, mx + 11, my + o), fill=(140, 40, 50))
    else:
        d.arc((mx - 13, my - 10, mx + 13, my + 6), 20, 160, fill=(140, 40, 50), width=4)

def draw_robo(d, cx, by, t, talking):
    bob = math.sin(t * 2.3 + 1) * 7
    y = by - 20 + bob
    d.ellipse((cx - 70 + bob, by - 10, cx + 70 - bob, by + 10), fill=(0, 0, 0, 45))
    # jet flame
    fl = 22 + math.sin(t * 30) * 6
    d.polygon([(cx - 22, y - 40), (cx + 22, y - 40), (cx, y - 40 + fl + 18)], fill=(255, 170, 60))
    # arms
    sh = (cx - 72, y - 160)
    ang = (math.pi + 0.5 + math.sin(t * 5) * 0.4) if talking else (math.pi - 1.2)
    hx, hy = sh[0] + math.cos(ang) * 85, sh[1] - math.sin(ang) * 85
    d.line((sh, (hx, hy)), fill=(140, 160, 190), width=16)
    d.ellipse((hx - 16, hy - 16, hx + 16, hy + 16), fill=(91, 141, 239))
    d.line(((cx + 72, y - 160), (cx + 100, y - 90)), fill=(140, 160, 190), width=16)
    d.ellipse((cx + 84, y - 106, cx + 116, y - 74), fill=(91, 141, 239))
    # body
    d.rounded_rectangle((cx - 75, y - 200, cx + 75, y - 40), 30, fill=(91, 141, 239))
    d.rounded_rectangle((cx - 40, y - 165, cx + 40, y - 95), 14, fill=(60, 100, 200))
    rtext(d, (cx, y - 158), 'AI', 34, (220, 235, 255))
    # neck + head
    d.rectangle((cx - 15, y - 220, cx + 15, y - 195), fill=(140, 160, 190))
    hy0 = y - 300
    d.line((cx, hy0 - 70, cx, hy0 - 110), fill=(140, 160, 190), width=6)
    lit = (math.sin(t * 4) > 0)
    d.ellipse((cx - 12, hy0 - 124, cx + 12, hy0 - 100), fill=(255, 80, 90) if lit else (150, 50, 60))
    d.rounded_rectangle((cx - 95, hy0 - 75, cx + 95, hy0 + 82), 36, fill=(223, 231, 242))
    d.rounded_rectangle((cx - 78, hy0 - 58, cx + 78, hy0 + 66), 26, fill=(29, 43, 68))
    blink = ((t + 1.1) % 3.9) < 0.13
    for ex in (cx - 50, cx + 6):
        ox = -4
        if blink:
            d.rounded_rectangle((ex + ox, hy0 - 2, ex + 44 + ox, hy0 + 6), 4, fill=(80, 230, 255))
        else:
            d.rounded_rectangle((ex + ox, hy0 - 26, ex + 44 + ox, hy0 + 14), 12, fill=(80, 230, 255))
    if talking:
        for i in range(7):
            h = 4 + abs(math.sin(t * 14 + i * 1.3)) * 18
            x = cx - 42 + i * 13
            d.rounded_rectangle((x, hy0 + 42 - h / 2, x + 8, hy0 + 42 + h / 2), 3, fill=(80, 230, 255))
    else:
        d.arc((cx - 26, hy0 + 18, cx + 26, hy0 + 50), 20, 160, fill=(80, 230, 255), width=5)
    d.ellipse((cx - 112, hy0 - 20, cx - 88, hy0 + 30), fill=(140, 160, 190))
    d.ellipse((cx + 88, hy0 - 20, cx + 112, hy0 + 30), fill=(140, 160, 190))

# ---------------- board visuals ----------------
BX0, BY0, BX1, BY1 = 300, 34, 980, 520
BW, BH = BX1 - BX0, BY1 - BY0
BCX = (BX0 + BX1) // 2

def street(d, ox, oy, sc=1.0):
    """simple street picture inside a rect starting at ox,oy size 560x330"""
    def P(x, y): return (ox + x * sc, oy + y * sc)
    d.rectangle((*P(0, 0), *P(560, 200)), fill=(170, 215, 245))
    d.ellipse((*P(460, 25), *P(520, 85)), fill=(255, 214, 90))
    for bx, bw, bh, c in [(20, 90, 150, (150, 160, 185)), (120, 70, 110, (180, 170, 160)), (330, 110, 170, (140, 150, 175)), (450, 90, 120, (175, 165, 190))]:
        d.rectangle((*P(bx, 200 - bh), *P(bx + bw, 200)), fill=c)
        for wy in range(int(200 - bh + 14), 190, 30):
            for wx in range(bx + 12, bx + bw - 14, 24):
                d.rectangle((*P(wx, wy), *P(wx + 12, wy + 14)), fill=(230, 240, 255))
    d.rectangle((*P(0, 200), *P(560, 330)), fill=(90, 95, 105))
    for x in range(10, 560, 70):
        d.rectangle((*P(x, 262), *P(x + 40, 268)), fill=(240, 240, 240))
    # car
    d.rounded_rectangle((*P(60, 235), *P(230, 290)), 14, fill=(230, 70, 70))
    d.rounded_rectangle((*P(95, 205), *P(190, 245)), 14, fill=(230, 70, 70))
    d.rectangle((*P(105, 212), *P(180, 238)), fill=(190, 225, 250))
    for wx in (100, 195):
        d.ellipse((*P(wx - 20, 272), *P(wx + 20, 312)), fill=(30, 30, 35))
    # person
    d.ellipse((*P(330, 168), *P(360, 198)), fill=SKIN)
    d.rounded_rectangle((*P(326, 198), *P(364, 260)), 10, fill=(60, 150, 110))
    d.rectangle((*P(330, 258), *P(342, 300)), fill=(50, 50, 80))
    d.rectangle((*P(348, 258), *P(360, 300)), fill=(50, 50, 80))
    # dog
    d.rounded_rectangle((*P(410, 262), *P(480, 292)), 12, fill=(190, 140, 90))
    d.ellipse((*P(470, 245), *P(505, 278)), fill=(190, 140, 90))
    for lx in (418, 434, 456, 470):
        d.rectangle((*P(lx, 288), *P(lx + 7, 312)), fill=(170, 120, 75))
    return {'car': (60, 202, 232, 314), 'person': (322, 164, 368, 302), 'dog': (406, 242, 508, 314)}

def detbox(d, rect, label, color, prog, ox, oy, sc=1.0, lw=4, fs=22):
    if prog <= 0: return
    x0, y0, x1, y1 = [v * sc for v in rect]
    x0 += ox; x1 += ox; y0 += oy; y1 += oy
    p = pop(prog)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    hw, hh = (x1 - x0) / 2 * (0.6 + 0.4 * p), (y1 - y0) / 2 * (0.6 + 0.4 * p)
    d.rectangle((cx - hw, cy - hh, cx + hw, cy + hh), outline=color, width=lw)
    if prog > 0.5:
        f = F(fs)
        tw = f.getlength(label, direction='rtl')
        d.rectangle((cx - hw - lw // 2, cy - hh - fs - 12, cx - hw + tw + 14, cy - hh), fill=color)
        d.text((cx - hw + 7, cy - hh - fs - 14), label, font=f, fill='white', direction='rtl')

def lt(L, i):
    return L[i][2] if i < len(L) else 999

def board_intro(img, d, t, L):
    p = ease((t - 0.2) / 0.8)
    for i, ch in enumerate('YOLO'):
        q = pop((t - 0.3 - i * 0.15) / 0.5)
        if q <= 0: continue
        x = BCX - 210 + i * 140
        yy = 230 - (1 - q) * 80 + math.sin(t * 3 + i) * 6
        col = [(255, 90, 110), (255, 180, 60), (80, 200, 140), (90, 140, 240)][i]
        d.text((x, yy), ch, font=F(int(170 * q) + 1, 900), fill=col, anchor='mm')
    if t > 1.4:
        rtext(d, (BCX, 318), 'شنو هو YOLO؟', 52, (40, 50, 80), 900)
    if t > 2.0:
        rtext(d, (BCX, 398), 'وين يستخدم؟ ودراسة حالة: الطائرات المسيّرة', 30, (90, 100, 130), 700)
    if t > 2.6:
        q = ease((t - 2.6) / 0.5)
        d.rounded_rectangle((BCX - 300, 458, BCX + 300, 506), 20, fill=(int(255 - 15 * q), int(255 - 13 * q), 255))
        rtext(d, (BCX, 462), 'إعداد: أحمد ماجد حميد   •   بإشراف الأستاذ: صلاح طه علاوي', 22, (50, 60, 90), 900)

def board_meaning(img, d, t, L):
    words = [('Y', 'ou'), ('O', 'nly'), ('L', 'ook'), ('O', 'nce')]
    x = BX0 + 60
    for i, (a, b) in enumerate(words):
        q = ease((t - 0.4 - i * 0.35) / 0.4)
        if q <= 0: continue
        f1, f2 = F(80, 900), F(60, 700)
        yy = 110 + (1 - q) * 30
        d.text((x, yy), a, font=f1, fill=(255, 90, 110), anchor='ls')
        x2 = x + f1.getlength(a)
        d.text((x2, yy), b, font=f2, fill=(50, 60, 90), anchor='ls')
        x = x2 + f2.getlength(b) + 22
    if t > 2.2:
        rtext(d, (BCX, 150), '"تباوع مرة وحدة بس"', 40, (90, 100, 130), 700)
    # eye scanning
    t2 = t - lt(L, 2) + 0.2
    if t2 > 0:
        q = ease(t2 / 0.6)
        ex, ey = BCX - 170, 340
        d.ellipse((ex - 90 * q, ey - 50 * q, ex + 90 * q, ey + 50 * q), fill='white', outline=(50, 60, 90), width=6)
        px = ex + math.sin(t * 2) * 30 * q
        d.ellipse((px - 30 * q, ey - 30 * q, px + 30 * q, ey + 30 * q), fill=(60, 120, 220))
        d.ellipse((px - 12 * q, ey - 12 * q, px + 12 * q, ey + 12 * q), fill=(20, 20, 30))
        items = [('شنو هو؟', '→ سيارة'), ('وين مكانه؟', '→ صندوق حوله')]
        for i, (a, b) in enumerate(items):
            qq = ease((t2 - 0.8 - i * 0.6) / 0.4)
            if qq <= 0: continue
            yy = 300 + i * 80
            d.rounded_rectangle((BCX - 20, yy - 28, BCX + 300, yy + 32), 16, fill=(235, 242, 255))
            rtext(d, (BCX + 285, yy - 20), a, 30, (50, 60, 90), 900, 'ra')
            rtext(d, (BCX + 120, yy - 18), b.replace('→ ', ''), 26, (255, 90, 110), 700, 'ra')

def board_how(img, d, t, L):
    sc = 1.0
    ox, oy = BCX - 280, BY0 + 60
    boxes = street(d, ox, oy, sc)
    rtext(d, (BCX, BY0 + 8), 'خطوة بخطوة', 32, (50, 60, 90), 900)
    # grid
    g = ease((t - lt(L, 0) - 0.5) / 0.8)
    if g > 0:
        n = 7
        for i in range(1, n):
            x = ox + 560 * i / n; y = oy + 330 * i / n
            d.line((x, oy, x, oy + 330 * g), fill=(255, 255, 255, 220), width=2)
            d.line((ox, y, ox + 560 * g, y), fill=(255, 255, 255, 220), width=2)
    # scanning highlight on cells (during line 1)
    t1 = t - lt(L, 1)
    if 0 < t1 < 3.5:
        k = int(t1 * 10) % 49
        cx_, cy_ = k % 7, k // 7
        d.rectangle((ox + cx_ * 80, oy + cy_ * 330 / 7, ox + (cx_ + 1) * 80, oy + (cy_ + 1) * 330 / 7), outline=(255, 230, 60), width=4)
    tb = t - lt(L, 1) - 2.0
    detbox(d, boxes['car'], 'سيارة 0.94', (230, 60, 90), tb / 0.4, ox, oy, sc)
    detbox(d, boxes['person'], 'شخص 0.91', (40, 170, 110), (tb - 0.5) / 0.4, ox, oy, sc)
    detbox(d, boxes['dog'], 'كلب 0.88', (60, 110, 230), (tb - 1.0) / 0.4, ox, oy, sc)
    if t > lt(L, 3):
        q = pop((t - lt(L, 3)) / 0.5)
        d.rounded_rectangle((BCX - 210, BY1 - 70, BCX + 210, BY1 - 14), 20, fill=(255, 205, 80))
        rtext(d, (BCX, BY1 - 68), 'نظرة وحدة = كل الأشياء', int(30 * q) + 1, (50, 40, 20), 900)

def board_speed(img, d, t, L):
    rtext(d, (BCX, BY0 + 4), 'السرعة', 38, (50, 60, 90), 900)
    cx, cy, r = BCX, 370, 180
    d.pieslice((cx - r, cy - r, cx + r, cy + r), 180, 360, fill=(235, 242, 255))
    for a, c in [(180, (120, 200, 140)), (240, (255, 205, 80)), (300, (255, 120, 120))]:
        d.arc((cx - r, cy - r, cx + r, cy + r), a, a + 60, fill=c, width=26)
    for i in range(11):
        a = math.radians(180 + i * 18)
        d.line((cx + math.cos(a) * (r - 40), cy + math.sin(a) * (r - 40), cx + math.cos(a) * (r - 28), cy + math.sin(a) * (r - 28)), fill=(80, 90, 110), width=4)
    v = ease((t - lt(L, 1)) / 2.5) * 0.85 + math.sin(t * 8) * 0.01 * (t > lt(L, 1))
    a = math.radians(180 + 180 * v)
    d.line((cx, cy, cx + math.cos(a) * (r - 50), cy + math.sin(a) * (r - 50)), fill=(230, 60, 90), width=10)
    d.ellipse((cx - 18, cy - 18, cx + 18, cy + 18), fill=(50, 60, 90))
    fps = int(v / 0.85 * 45)
    d.text((cx, cy + 22), f'{fps} FPS', font=F(56, 900), fill=(50, 60, 90), anchor='ma')
    rtext(d, (cx, cy + 88), 'صورة بالثانية — تكفي للفيديو المباشر', 24, (90, 100, 130), 700)
    # film strip
    off = (t * 220) % 90
    for i in range(-1, 9):
        x = BX0 + 20 + i * 90 - off + 90
        if x < BX0 + 10 or x > BX1 - 90: continue
        d.rounded_rectangle((x, 100, x + 76, 150), 6, fill=(50, 60, 90))
        d.rectangle((x + 8, 108, x + 68, 142), fill=(170, 215, 245))
        if t > lt(L, 1):
            d.rectangle((x + 14, 114, x + 40, 138), outline=(230, 60, 90), width=3)

USES = [('سيارات ذاتية القيادة', 'car'), ('كاميرات الأمن', 'cam'), ('الطب', 'med'),
        ('المتاجر', 'shop'), ('الزراعة', 'farm'), ('الرياضة', 'ball')]

def icon(d, kind, cx, cy, s=1.0):
    if kind == 'car':
        d.rounded_rectangle((cx - 40, cy - 5, cx + 40, cy + 20), 8, fill=(230, 70, 70))
        d.rounded_rectangle((cx - 22, cy - 25, cx + 22, cy), 8, fill=(230, 70, 70))
        for wx in (-22, 22): d.ellipse((cx + wx - 10, cy + 12, cx + wx + 10, cy + 32), fill=(30, 30, 35))
    elif kind == 'cam':
        d.rounded_rectangle((cx - 40, cy - 20, cx + 25, cy + 15), 8, fill=(80, 90, 120))
        d.polygon([(cx + 25, cy - 8), (cx + 45, cy - 20), (cx + 45, cy + 15), (cx + 25, cy + 4)], fill=(80, 90, 120))
        d.ellipse((cx - 15, cy - 12, cx + 5, cy + 8), fill=(255, 80, 90))
    elif kind == 'med':
        d.rounded_rectangle((cx - 12, cy - 35, cx + 12, cy + 35), 6, fill=(230, 60, 90))
        d.rounded_rectangle((cx - 35, cy - 12, cx + 35, cy + 12), 6, fill=(230, 60, 90))
    elif kind == 'shop':
        d.polygon([(cx - 40, cy - 20), (cx + 35, cy - 20), (cx + 25, cy + 12), (cx - 30, cy + 12)], fill=(255, 170, 60))
        d.line((cx - 40, cy - 20, cx - 50, cy - 32), fill=(80, 90, 120), width=5)
        for wx in (-22, 18): d.ellipse((cx + wx - 8, cy + 16, cx + wx + 8, cy + 32), fill=(80, 90, 120))
    elif kind == 'farm':
        d.line((cx, cy + 30, cx, cy - 20), fill=(60, 150, 80), width=7)
        d.ellipse((cx - 38, cy - 20, cx, cy), fill=(80, 190, 100))
        d.ellipse((cx, cy - 36, cx + 38, cy - 14), fill=(80, 190, 100))
        d.rectangle((cx - 40, cy + 26, cx + 40, cy + 34), fill=(140, 100, 60))
    elif kind == 'ball':
        d.ellipse((cx - 32, cy - 32, cx + 32, cy + 32), fill='white', outline=(40, 40, 50), width=4)
        d.regular_polygon((cx, cy, 13), 5, fill=(40, 40, 50))
    elif kind == 'rescue':
        d.ellipse((cx - 34, cy - 34, cx + 34, cy + 34), outline=(255, 120, 60), width=12)
        d.ellipse((cx - 10, cy - 10, cx + 10, cy + 10), fill=(255, 120, 60))
    elif kind == 'tower':
        d.polygon([(cx, cy - 40), (cx - 26, cy + 34), (cx + 26, cy + 34)], outline=(80, 90, 120), width=5)
        d.line((cx - 34, cy - 18, cx + 34, cy - 18), fill=(80, 90, 120), width=5)
        d.line((cx - 14, cy + 4, cx + 14, cy + 4), fill=(80, 90, 120), width=4)
        d.line((cx + 20, cy - 32, cx + 4, cy - 10, cx + 16, cy - 10, cx, cy + 12), fill=(255, 200, 40), width=4)
    elif kind == 'traffic':
        d.rounded_rectangle((cx - 18, cy - 40, cx + 18, cy + 40), 8, fill=(60, 65, 80))
        for i, c in enumerate([(240, 70, 70), (255, 200, 40), (80, 200, 110)]):
            d.ellipse((cx - 11, cy - 33 + i * 24, cx + 11, cy - 11 + i * 24), fill=c)

def board_uses(img, d, t, L):
    rtext(d, (BCX, BY0 + 10), 'وين يستخدم YOLO؟', 40, (50, 60, 90), 900)
    t0 = lt(L, 1)
    for i, (lab, k) in enumerate(USES):
        q = pop((t - t0 - 0.3 - i * 0.55) / 0.45)
        if q <= 0: continue
        col, row = 2 - (i % 3), i // 3   # RTL order
        cx = BX0 + 120 + col * 220; cy = 180 + row * 180
        w, h = 95 * q, 75 * q
        d.rounded_rectangle((cx - w, cy - h, cx + w, cy + h), 22, fill=(235, 242, 255), outline=(200, 212, 235), width=3)
        if q > 0.6:
            icon(d, k, cx, cy - 18)
            rtext(d, (cx, cy + 26), lab, 22, (50, 60, 90), 900)

def drone(d, cx, cy, t, s=1.0):
    def P(x, y): return (cx + x * s, cy + y * s)
    for ax in (-1, 1):
        d.line((*P(0, 0), *P(ax * 90, -10)), fill=(70, 80, 100), width=int(10 * s))
        px, py = P(ax * 90, -22)
        d.rectangle((px - 4 * s, py, px + 4 * s, py + 14 * s), fill=(70, 80, 100))
        sp = abs(math.sin(t * 40 + ax)) * 50 * s + 10 * s
        d.ellipse((px - sp, py - 5 * s, px + sp, py + 5 * s), fill=(150, 160, 180))
    d.rounded_rectangle((*P(-48, -18), *P(48, 22)), int(14 * s), fill=(240, 244, 250), outline=(70, 80, 100), width=max(2, int(4 * s)))
    d.ellipse((*P(-14, 12), *P(14, 40)), fill=(40, 50, 70))
    d.ellipse((*P(-6, 20), *P(6, 32)), fill=(80, 230, 255))

def board_drone(img, d, t, L):
    d.rectangle((BX0 + 4, BY0 + 4, BX1 - 4, BY1 - 4), fill=(190, 228, 250))
    for i, (x, y) in enumerate([(380, 120), (720, 90), (860, 170)]):
        xx = BX0 + ((x - BX0 - t * 20 * (i + 1)) % (BW - 120)) + 20
        d.ellipse((xx, y, xx + 90, y + 36), fill='white'); d.ellipse((xx + 30, y - 18, xx + 90, y + 24), fill='white')
    d.rectangle((BX0 + 4, 420, BX1 - 4, BY1 - 4), fill=(120, 190, 110))
    q = ease(t / 1.6)
    dx = BX0 - 100 + q * (BW / 2 + 100) + math.sin(t * 1.3) * 20
    drone(d, dx, 260 + math.sin(t * 2.2) * 14, t, 1.5)
    if t > 0.8:
        k = pop((t - 0.8) / 0.5)
        d.rounded_rectangle((BCX - 260, 52, BCX + 260, 120), 24, fill=(50, 60, 90))
        rtext(d, (BCX, 56), 'دراسة حالة: الطائرات المسيّرة', int(36 * k) + 1, 'white', 900)

def aerial(d, t):
    """top-down scrolling scene; returns list of objects in screen coords"""
    ox, oy = BX0 + 4, BY0 + 4
    w, h = BW - 8, BH - 8
    scroll = t * 40
    d.rectangle((ox, oy, ox + w, oy + h), fill=(132, 186, 106))
    # field stripes
    for i in range(-2, 12):
        y = oy + (i * 70 + scroll) % (14 * 70) - 140
        d.rectangle((ox, y, ox + 200, y + 34), fill=(150, 200, 110))
    # road vertical
    rx = ox + 330
    d.rectangle((rx, oy, rx + 140, oy + h), fill=(95, 98, 108))
    for i in range(-1, 10):
        y = oy + (i * 80 + scroll) % 800 - 80
        d.rectangle((rx + 66, y, rx + 74, y + 40), fill=(240, 240, 240))
    # buildings right
    for i in range(-1, 6):
        y = oy + (i * 140 + scroll) % 840 - 140
        d.rectangle((ox + 520, y, ox + 640, y + 100), fill=(200, 190, 180), outline=(150, 140, 130), width=4)
    objs = []
    random.seed(4)
    cars = [(rx + 20, 0, (220, 70, 70)), (rx + 85, 260, (70, 120, 220)), (rx + 20, 470, (240, 200, 60)), (rx + 85, 650, (240, 240, 240))]
    for x, y0, c in cars:
        y = oy + (y0 + scroll * (1.8 if x < rx + 60 else 0.6)) % 840 - 120
        d.rounded_rectangle((x, y, x + 36, y + 62), 8, fill=c)
        d.rectangle((x + 6, y + 10, x + 30, y + 24), fill=(60, 70, 90))
        objs.append(('سيارة', (x - 4, y - 4, x + 40, y + 66), (230, 60, 90)))
    people = [(ox + 90, 60), (ox + 140, 300), (ox + 250, 520), (ox + 580, 230), (ox + 270, 130)]
    for x, y0 in people:
        y = oy + (y0 + scroll) % 840 - 120
        d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(60, 150, 230)); d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(70, 42, 30))
        objs.append(('شخص', (x - 14, y - 14, x + 14, y + 14), (40, 170, 110)))
    return objs

_MASK = None
def board_aerial(img, d0, t, L):
    global _MASK
    if _MASK is None:
        _MASK = Image.new('L', (W, H), 0)
        ImageDraw.Draw(_MASK).rounded_rectangle((BX0, BY0, BX1, BY1), 26, fill=255)
    tmp = img.copy(); d = ImageDraw.Draw(tmp, 'RGBA')
    _board_aerial(tmp, d, t, L)
    img.paste(tmp, (0, 0), _MASK)

def _board_aerial(img, d, t, L):
    objs = aerial(d, t)
    on = t > lt(L, 0) + 1.6
    if on:
        for lab, r, c in objs:
            if r[1] < BY0 + 30 or r[3] > BY1 - 10: continue
            q = min(1, (t - lt(L, 0) - 1.6) / 0.4)
            d.rectangle(r, outline=c, width=3)
            if q >= 1:
                f = F(16)
                tw = f.getlength(lab, direction='rtl')
                d.rectangle((r[0] - 1, r[1] - 22, r[0] + tw + 10, r[1]), fill=c)
                d.text((r[0] + 5, r[1] - 24), lab, font=f, fill='white', direction='rtl')
    # HUD
    d.rectangle((BX0 + 4, BY0 + 4, BX1 - 4, BY0 + 46), fill=(20, 25, 35))
    d.ellipse((BX0 + 20, BY0 + 17, BX0 + 34, BY0 + 31), fill=(255, 60, 60) if int(t * 2) % 2 else (120, 30, 30))
    d.text((BX0 + 44, BY0 + 10), 'REC  ALT 60m', font=F(22), fill='white')
    if on:
        n_c = sum(1 for o in objs if o[0] == 'سيارة' and o[1][1] > BY0 + 30 and o[1][3] < BY1 - 10)
        n_p = sum(1 for o in objs if o[0] == 'شخص' and o[1][1] > BY0 + 30 and o[1][3] < BY1 - 10)
        rtext(d, (BX1 - 20, BY0 + 8), f'YOLO: أشخاص {n_p} • سيارات {n_c}', 24, (80, 230, 255), 900, 'ra')
    for (a, b) in [((BX0 + 14, BY0 + 60), (1, 1)), ((BX1 - 14, BY0 + 60), (-1, 1)), ((BX0 + 14, BY1 - 14), (1, -1)), ((BX1 - 14, BY1 - 14), (-1, -1))]:
        d.line((a[0], a[1], a[0] + 30 * b[0], a[1]), fill='white', width=4)
        d.line((a[0], a[1], a[0], a[1] + 30 * b[1]), fill='white', width=4)

DUSES = [('البحث عن المفقودين', 'rescue'), ('فحص المحاصيل', 'farm'), ('فحص الأبراج والجسور', 'tower'), ('مراقبة الزحام', 'traffic')]
def board_droneuses(img, d, t, L):
    rtext(d, (BCX, BY0 + 10), 'الدرون + YOLO بالشغل', 40, (50, 60, 90), 900)
    t0 = lt(L, 1)
    for i, (lab, k) in enumerate(DUSES):
        q = pop((t - t0 - 0.4 - i * 0.9) / 0.45)
        if q <= 0: continue
        col, row = 1 - (i % 2), i // 2
        cx = BX0 + 180 + col * 320; cy = 190 + row * 175
        w, h = 145 * q, 72 * q
        d.rounded_rectangle((cx - w, cy - h, cx + w, cy + h), 22, fill=(235, 242, 255), outline=(200, 212, 235), width=3)
        if q > 0.6:
            icon(d, k, cx + 85, cy)
            rtext(d, (cx + 30, cy - 20), lab, 24, (50, 60, 90), 900, 'ra')
    drone(d, BCX + math.sin(t * 0.9) * 260, BY1 - 40 + math.sin(t * 2) * 6, t, 0.6)

def board_challenges(img, d, t, L):
    rtext(d, (BCX, BY0 + 10), 'التحديات والحلول', 40, (50, 60, 90), 900)
    t1 = lt(L, 1)
    if t > t1:
        q = ease((t - t1) / 0.5)
        # small objects: tiny view
        x0, y0 = BX0 + 380, 110
        d.rounded_rectangle((x0, y0, x0 + 270, y0 + 180), 14, fill=(132, 186, 106))
        for i, (x, y) in enumerate([(40, 50), (120, 90), (200, 40), (90, 140), (230, 130)]):
            d.ellipse((x0 + x - 4, y0 + y - 4, x0 + x + 4, y0 + y + 4), fill=(60, 150, 230))
            if q > 0.5: d.rectangle((x0 + x - 9, y0 + y - 9, x0 + x + 9, y0 + y + 9), outline=(255, 230, 60), width=2)
        rtext(d, (x0 + 135, y0 + 188), 'الأشياء صغيرة من فوك', 24, (180, 60, 80), 900)
        # battery & chip
        x1 = BX0 + 40
        d.rounded_rectangle((x1, 130, x1 + 120, 190), 10, outline=(80, 90, 120), width=6)
        d.rectangle((x1 + 120, 148, x1 + 132, 172), fill=(80, 90, 120))
        lvl = 0.25 + 0.05 * math.sin(t * 3)
        d.rectangle((x1 + 10, 140, x1 + 10 + 100 * lvl, 180), fill=(240, 80, 80))
        cx = x1 + 240
        d.rounded_rectangle((cx - 40, 120, cx + 40, 200), 10, fill=(60, 70, 95))
        for i in range(5):
            d.line((cx - 50, 128 + i * 16, cx - 40, 128 + i * 16), fill=(60, 70, 95), width=4)
            d.line((cx + 40, 128 + i * 16, cx + 50, 128 + i * 16), fill=(60, 70, 95), width=4)
        d.text((cx, 160), 'CPU', font=F(22), fill='white', anchor='mm')
        rtext(d, (x1 + 150, 214), 'معالج وبطارية محدودين', 24, (180, 60, 80), 900)
    t2 = lt(L, 2)
    if t > t2:
        q = pop((t - t2) / 0.5)
        for i, (txt, c) in enumerate([('نسخة خفيفة من YOLO', (80, 200, 140)), ('تدريب على صور جوية', (90, 140, 240))]):
            qq = pop((t - t2 - i * 0.8) / 0.5)
            if qq <= 0: continue
            cx = BX0 + 175 + (1 - i) * 330; cy = 380
            w = 150 * qq
            d.rounded_rectangle((cx - w, cy - 50, cx + w, cy + 50), 26, fill=c)
            if qq > 0.6: rtext(d, (cx, cy - 22), '✔ ' if False else txt, 28, 'white', 900)

def board_outro(img, d, t, L):
    rtext(d, (BCX, BY0 + 14), 'الخلاصة', 46, (50, 60, 90), 900)
    pts = ['يشوف الصورة مرة وحدة', 'يكشف الأشياء بسرعة', 'يخلي الدرون أذكى']
    for i, p in enumerate(pts):
        q = ease((t - 0.8 - i * 1.0) / 0.4)
        if q <= 0: continue
        y = 150 + i * 95
        x = BX1 - 80 + (1 - q) * 40
        d.ellipse((x - 4, y + 4, x + 44, y + 52), fill=(80, 200, 140))
        d.line((x + 8, y + 28, x + 18, y + 40, x + 34, y + 16), fill='white', width=6)
        rtext(d, (x - 24, y), p, 38, (50, 60, 90), 900, 'ra')
    if t > lt(L, 1):
        q = pop((t - lt(L, 1)) / 0.5)
        d.text((BCX, 470), 'YOLO', font=F(int(70 * q) + 1, 900), fill=(255, 90, 110), anchor='mm')

def board_credits(img, d, t, L):
    for i, (lab, nm, c) in enumerate([('إعداد', 'أحمد ماجد حميد', (38, 150, 170)),
                                      ('بإشراف الأستاذ', 'صلاح طه علاوي', (91, 141, 239))]):
        q = pop((t - 0.4 - i * 0.7) / 0.5)
        if q <= 0: continue
        cy = 170 + i * 170
        d.rounded_rectangle((BCX - 270 * q, cy - 70, BCX + 270 * q, cy + 70), 30, fill=c)
        if q > 0.6:
            rtext(d, (BCX, cy - 58), lab, 30, (225, 240, 255), 700)
            rtext(d, (BCX, cy - 14), nm, 48, 'white', 900)
    if t > 2.0:
        rtext(d, (BCX, BY1 - 60), 'YOLO والطائرات المسيّرة', 26, (90, 100, 130), 700)

BOARDS = {'credits': board_credits, 'intro': board_intro, 'meaning': board_meaning, 'how': board_how, 'speed': board_speed,
          'uses': board_uses, 'drone': board_drone, 'aerial': board_aerial, 'droneuses': board_droneuses,
          'challenges': board_challenges, 'outro': board_outro}

# ---------------- background + bubble ----------------
def make_bg():
    bg = Image.new('RGB', (W, H))
    d = ImageDraw.Draw(bg)
    for y in range(H):
        k = y / H
        d.line((0, y, W, y), fill=(int(255 - 40 * k), int(236 - 20 * k), int(214 - 10 * k)))
    d.rectangle((0, 640, W, H), fill=(214, 186, 150))
    d.rectangle((0, 636, W, 646), fill=(190, 160, 125))
    for x, y, r, c in [(80, 90, 60, (255, 210, 190)), (1190, 120, 80, (210, 225, 255)), (1150, 520, 40, (255, 225, 170))]:
        d.ellipse((x - r, y - r, x + r, y + r), fill=c)
    d.rounded_rectangle((BX0 - 6, BY0 - 6, BX1 + 6, BY1 + 6), 30, fill=(70, 80, 110))
    d.rounded_rectangle((BX0, BY0, BX1, BY1), 26, fill=(251, 252, 255))
    return bg

def wrap(text, size, maxw):
    f = F(size, 700); lines = []; cur = ''
    for w in text.split():
        trial = (cur + ' ' + w).strip()
        if f.getlength(trial, direction='rtl') > maxw and cur:
            lines.append(cur); cur = w
        else:
            cur = trial
    lines.append(cur); return lines

def draw_bubble(img, d, sp, text, prog):
    if prog <= 0: return
    q = pop(prog)
    lines = wrap(text, 30, 600)
    bh = 26 + 46 * len(lines)
    x0, x1 = BX0 + 10, BX1 - 10
    y1 = 705; y0 = y1 - bh
    cy = (y0 + y1) / 2
    sc = 0.85 + 0.15 * q
    hx = (x1 - x0) / 2 * sc; hy = bh / 2 * sc
    cx = (x0 + x1) / 2
    col = (225, 246, 244) if sp == S else (226, 244, 255)
    edge = (38, 150, 170) if sp == S else (60, 120, 220)
    if sp == S:
        tail = [(cx - hx + 20, cy - 10), (cx - hx - 40, cy - 40), (cx - hx + 20, cy + 20)]
    else:
        tail = [(cx + hx - 20, cy - 10), (cx + hx + 40, cy - 40), (cx + hx - 20, cy + 20)]
    d.polygon(tail, fill=edge)
    d.rounded_rectangle((cx - hx, cy - hy, cx + hx, cy + hy), 26, fill=col, outline=edge, width=5)
    name = 'أحمد' if sp == S else 'روبو'
    nx = cx + hx - 30 if sp == S else cx - hx + 30
    an = 'ra' if sp == S else 'la'
    f = F(22, 900)
    nw = f.getlength(name, direction='rtl')
    bx = nx - nw - 16 if sp == S else nx - 8
    d.rounded_rectangle((bx, cy - hy - 18, bx + nw + 24, cy - hy + 16), 14, fill=edge)
    d.text((bx + 12, cy - hy - 20), name, font=f, fill='white', direction='rtl')
    if q > 0.7:
        for i, ln in enumerate(lines):
            rtext(d, (cx, cy - hy + 14 * sc + i * 46), ln, 30, (40, 45, 65), 700)

AHMED_X, ROBO_X, BASE = 150, 1130, 700

def render_frame(bg, name, L, dur, t, gt):
    img = bg.copy()
    d = ImageDraw.Draw(img, 'RGBA')
    BOARDS[name](img, d, t, L)
    cur = None
    for sp, tx, a, b in L:
        if a <= t < b: cur = (sp, tx, a, b)
    draw_ahmed(d, AHMED_X, BASE, gt, cur is not None and cur[0] == S)
    draw_robo(d, ROBO_X, BASE, gt, cur is not None and cur[0] == R)
    if cur:
        draw_bubble(img, d, cur[0], cur[1], (t - cur[2]) / 0.3)
    # scene fade in / out
    a = 1.0
    if t < 0.3: a = t / 0.3
    if t > dur - 0.25: a = max(0, (dur - t) / 0.25)
    if a < 1:
        img = Image.blend(Image.new('RGB', (W, H), (255, 245, 235)), img, a)
    return img

def render_scene(i, out):
    name, L, dur = TIMELINE[i]
    bg = make_bg()
    g0 = sum(x[2] for x in TIMELINE[:i])
    n = int(round(dur * FPS))
    tmp = out.replace('.mp4', '.tmp.mp4')
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for f in range(n):
        t = f / FPS
        p.stdin.write(render_frame(bg, name, L, dur, t, g0 + t).tobytes())
    p.stdin.close(); p.wait()
    if p.returncode == 0: os.replace(tmp, out)
    return n

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'still':
        i = int(sys.argv[2]); t = float(sys.argv[3])
        name, L, dur = TIMELINE[i]
        render_frame(make_bg(), name, L, dur, t, t).save(sys.argv[4])
    elif cmd == 'scene':
        i = int(sys.argv[2]); render_scene(i, f'./out/s{i:02d}.mp4')
    elif cmd == 'timeline':
        json.dump([[n, L, d] for n, L, d in TIMELINE], open('./timeline.json', 'w'), ensure_ascii=False)
        print(sum(x[2] for x in TIMELINE))
