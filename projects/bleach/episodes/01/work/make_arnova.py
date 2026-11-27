import math
import pathops
from fontTools.ttLib import TTFont
from fontTools.pens.ttGlyphPen import TTGlyphPen

SRC = '../../../fonts/ArnovaITC.ttf'
OUT = '../../../fonts/ArnovaITCRU.ttf'
font = TTFont(SRC)
glyf = font['glyf']
hmtx = font['hmtx']
CREATED = []


def path_of(name):
    p = pathops.Path()
    glyf[name].draw(p.getPen(), glyf)
    return p


def rect(x0, y0, x1, y1):
    p = pathops.Path()
    p.moveTo(x0, y0); p.lineTo(x1, y0); p.lineTo(x1, y1); p.lineTo(x0, y1); p.close()
    return p


def inter(a, b):
    o = pathops.Path()
    pathops.intersection([a], [b], o.getPen(), fix_winding=True)
    return o


def unite(paths):
    paths = [p for p in paths if p is not None]
    if len(paths) == 1:
        return paths[0]
    o = pathops.Path()
    pathops.union(paths, o.getPen(), fix_winding=True)
    return o


def cut(a, b):
    o = pathops.Path()
    pathops.difference([a], [b], o.getPen(), fix_winding=True)
    return o


def clip(name, x0, y0, x1, y1):
    return inter(path_of(name), rect(x0, y0, x1, y1))


def norm(p):
    if not p.clockwise:
        p.reverse()
    return p


def move(p, dx=0, dy=0):
    return p.transform(translateX=dx, translateY=dy)


def mirror(p, width):
    return p.transform(scaleX=-1, translateX=width)


def scale_about(p, sx=1.0, sy=1.0, cx=0.0, cy=0.0):
    return p.transform(scaleX=sx, scaleY=sy,
                       translateX=cx - cx * sx, translateY=cy - cy * sy)


def fit_y(p, bottom, top):
    b = p.bounds
    sy = (top - bottom) / (b[3] - b[1])
    return p.transform(scaleY=sy, translateY=bottom - b[1] * sy)


def fit_x(p, left, right):
    b = p.bounds
    sx = (right - left) / (b[2] - b[0])
    return p.transform(scaleX=sx, translateX=left - b[0] * sx)


def bar_at(p, left, right, bottom, top):
    return fit_x(fit_y(p, bottom, top), left, right)


def place_left(p, x):
    return move(p, dx=x - p.bounds[0])


def place_right(p, x):
    return move(p, dx=x - p.bounds[2])


def place_bottom(p, y):
    return move(p, dy=y - p.bounds[1])


def align_center(p, cx):
    b = p.bounds
    return move(p, dx=cx - (b[0] + b[2]) / 2)


def hashjit(x, y, seed):
    v = (int(x) * 73856093 ^ int(y) * 19349663 ^ int(seed) * 83492791) & 0xFFFFFFFF
    v = (v ^ (v >> 13)) * 1274126177 & 0xFFFFFFFF
    return ((v >> 16) & 0xFFFF) / 32767.5 - 1.0


def qbez(p0, p1, p2, n):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1])
            for t in (i / n for i in range(n + 1))]


def ribbon(pts, widths, seed=1, jitter=2.6, cap_skew=8):
    n = len(pts)
    left, right = [], []
    for i, (x, y) in enumerate(pts):
        if i == 0:
            dx, dy = pts[1][0] - x, pts[1][1] - y
        elif i == n - 1:
            dx, dy = x - pts[-2][0], y - pts[-2][1]
        else:
            dx, dy = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]
        L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L, dx / L
        hw = widths[i] / 2
        j1 = hashjit(x, y, seed) * jitter
        j2 = hashjit(x, y, seed + 7) * jitter
        left.append((x + nx * (hw + j1), y + ny * (hw + j1)))
        right.append((x - nx * (hw + j2), y - ny * (hw + j2)))
    if cap_skew:
        tx, ty = pts[1][0] - pts[0][0], pts[1][1] - pts[0][1]
        L = math.hypot(tx, ty) or 1
        left[0] = (left[0][0] - tx / L * cap_skew, left[0][1] - ty / L * cap_skew)
        tx, ty = pts[-1][0] - pts[-2][0], pts[-1][1] - pts[-2][1]
        L = math.hypot(tx, ty) or 1
        right[-1] = (right[-1][0] + tx / L * cap_skew, right[-1][1] + ty / L * cap_skew)
    p = pathops.Path()
    p.moveTo(*left[0])
    for q in left[1:]:
        p.lineTo(*q)
    p.lineTo(*right[-1])
    for q in reversed(right[:-1]):
        p.lineTo(*q)
    p.close()
    return p


def add(name, paths, cp):
    if not isinstance(paths, (list, tuple)):
        paths = [paths]
    paths = [norm(p) for p in paths]
    out = unite(paths) if len(paths) > 1 else paths[0]
    pen = TTGlyphPen(glyf)
    out.draw(pen)
    glyf[name] = pen.glyph()
    glyf[name].recalcBounds(glyf)
    hmtx[name] = (glyf[name].xMax - glyf[name].xMin + 90, 45)
    for t in font['cmap'].tables:
        if t.format in (4, 12):
            t.cmap[cp] = name
    CREATED.append(name)


def copy(src, name, cp, adv=None, **tf):
    p = path_of(src)
    if tf:
        p = p.transform(**tf)
    add(name, [p], cp)
    if adv is not None:
        hmtx[name] = (adv, glyf[name].xMin)


# ---------------- shared pieces ----------------
Tbar = clip('T', -40, 570, 690, 680)
tbar_low = clip('t', -20, 430, 610, 545)
Hbar = clip('H', 140, 230, 620, 375)
stemHl = clip('H', 20, -120, 240, 700)
stemHr = clip('H', 530, -110, 740, 780)
stemN = clip('n', 40, -40, 215, 600)
longstem = fit_y(stemN, -105, 690)

# Чистая кистевая стойка из 'l' — без заусенцев от перекладин H.
lstem = clip('l', 60, 30, 330, 760)  # без нижнего «фута»
lstem_r = mirror(lstem, 63 + 324)


def cbar(x0, x1, y0, y1, seed=0):
    # чистая кистевая планка без тонких концов
    h = y1 - y0
    cy = (y0 + y1) / 2
    pts = [(x0, cy), ((x0 + x1) / 2, cy + 1), (x1, cy)]
    widths = [h * 0.9, h, h * 0.95]
    return ribbon(pts, widths, seed=seed, jitter=2.5, cap_skew=6)


def cstem(x, y0, y1, w=150, right=False):
    # чистая кистевая стойка без «футов» и заусенцев
    cx = x + w / 2
    slant = -7 if right else 7
    pts = [(cx - slant, y0), (cx, (y0 + y1) / 2), (cx + slant, y1)]
    widths = [w * 0.9, w, w * 0.95]
    return ribbon(pts, widths, seed=int(x * 7 + y0 * 3 + (1 if right else 0)),
                  jitter=3.5, cap_skew=7)

# =====================================================================
# UPPER
# =====================================================================
for src, cp in [('A', 0x410), ('B', 0x412), ('E', 0x415), ('K', 0x41A),
                ('M', 0x41C), ('H', 0x41D), ('O', 0x41E), ('P', 0x420),
                ('C', 0x421), ('T', 0x422), ('X', 0x425)]:
    copy(src, 'uni%04X' % cp, cp)

b = path_of('b')
O = path_of('O')

# Б
add('uni0411', [b, bar_at(Tbar, 45, 640, 585, 672)], 0x411)
# Г
add('uni0413', [cstem(40, -100, 690), bar_at(Tbar, 40, 540, 585, 675)], 0x413)
# Д
add('uni0414', [
    bar_at(Tbar, 25, 690, 585, 675),
    cstem(540, -120, 690, 150, right=True),
    ribbon(qbez((185, 640), (135, 300), (70, -100), 14), [140] * 6 + [125] * 4 + [112] * 5, seed=31),
    cbar(0, 720, -145, -45, seed=51),
    cstem(10, -235, -120, 140),
    cstem(580, -235, -120, 140, right=True),
], 0x414)
# Ж
add('uni0416', [path_of('X'), cstem(325, 0, 680, 150)], 0x416)
# З
add('uni0417', [move(fit_y(path_of('three'), -5, 655), dy=5)], 0x417)
# И
add('uni0418', [mirror(path_of('N'), 740)], 0x418)
# Й
br = align_center(scale_about(fit_y(path_of('breve'), 705, 800), sx=0.9, sy=1.0, cy=750), 370)
add('uni0419', [path_of('uni0418'), br], 0x419)
# Л
add('uni041B', [
    cstem(560, -100, 690, 150, right=True),
    bar_at(Tbar, 40, 610, 585, 675),
    cstem(30, -100, 685, 160),
], 0x41B)
# П
add('uni041F', [cstem(40, -100, 690), cstem(550, -100, 690, 150, right=True),
                bar_at(Tbar, 20, 700, 585, 675)], 0x41F)
# У
add('uni0423', [
    ribbon(qbez((40, 650), (160, 330), (305, 30), 16), [120] * 6 + [100] * 6 + [78] * 5, seed=11),
    ribbon(qbez((595, 650), (460, 330), (305, 30), 16), [120] * 6 + [100] * 6 + [78] * 5, seed=12),
    ribbon(qbez((305, 75), (300, -80), (150, -255), 16), [95] * 8 + [72] * 5 + [42] * 4, seed=13),
], 0x423)
# Ф
add('uni0424', [O, cstem(316, -105, 757, 150)], 0x424)
# Ц
add('uni0426', [
    cstem(40, -110, 690, 150),
    cstem(530, -235, 690, 150, right=True),
    cbar(10, 680, -55, 35, seed=52),
], 0x426)
# Ч
add('uni0427', [cstem(40, 225, 690, 150), cstem(530, -110, 690, 150, right=True),
                bar_at(Hbar, 40, 560, 225, 355)], 0x427)
# Ш
add('uni0428', [cstem(40, -105, 690, 150), cstem(340, -105, 690, 150),
                cstem(650, -105, 690, 150, right=True),
                cbar(20, 800, -55, 45, seed=53)], 0x428)
# Щ
add('uni0429', [cstem(40, -105, 690, 150), cstem(340, -105, 690, 150),
                cstem(650, -235, 690, 150, right=True),
                cbar(20, 800, -55, 45, seed=53)], 0x429)
# Ь
add('uni042C', [scale_about(b, sx=1.08, sy=0.97, cy=0)], 0x42C)
# Ъ
add('uni042A', [path_of('uni042C'), bar_at(Hbar, -160, 120, 600, 690)], 0x42A)
# Ы
add('uni042B', [path_of('uni042C'), cstem(600, -100, 690, 150, right=True)], 0x42B)
# Э
add('uni042D', [mirror(path_of('C'), 717), bar_at(Hbar, 240, 650, 280, 400)], 0x42D)
# Ю
add('uni042E', [
    cstem(40, -105, 700, 150),
    place_left(scale_about(O, sx=0.86, sy=0.88, cx=391, cy=322), 250),
    cbar(120, 320, 300, 400, seed=59),
], 0x42E)
# Я
add('uni042F', [mirror(path_of('R'), 700)], 0x42F)
# Ё
dia = align_center(scale_about(fit_y(path_of('dieresis'), 700, 785), sx=0.8, sy=1.0, cy=742), 333)
add('uni0401', [path_of('E'), dia], 0x401)

# =====================================================================
# LOWER
# =====================================================================
for src, cp in [('a', 0x430), ('e', 0x435), ('o', 0x43E), ('p', 0x440),
                ('c', 0x441), ('x', 0x445), ('k', 0x43A), ('m', 0x43C)]:
    copy(src, 'uni%04X' % cp, cp)

add('uni0431', [path_of('six')], 0x431)
add('uni0443', [path_of('y')], 0x443)
add('uni043F', [path_of('n')], 0x43F)

b_low = cut(b, rect(-200, 320, 600, 950))
add('uni044C', [b_low, cstem(41, -80, 400, 140)], 0x44C)
add('uni044A', [b_low, cstem(41, -80, 400, 140), bar_at(Hbar, -130, 110, 320, 410)], 0x44A)
add('uni044B', [b_low, cstem(41, -80, 400, 140), cstem(520, -30, 400, 140, right=True)], 0x44B)

add('uni0432', [fit_y(scale_about(path_of('B'), sx=0.86, cx=305), -20, 405)], 0x432)
add('uni0433', [cstem(40, -55, 410, 130),
                bar_at(Tbar, 40, 390, 335, 415)], 0x433)
add('uni0434', [
    bar_at(Tbar, 20, 455, 325, 415),
    cstem(390, -60, 410, 120, right=True),
    ribbon(qbez((140, 395), (100, 180), (55, -75), 12), [115] * 5 + [105] * 4 + [92] * 4, seed=32),
    cbar(0, 500, -95, -15, seed=54),
    cstem(10, -160, -80, 110),
    cstem(390, -160, -80, 110, right=True),
], 0x434)
add('uni0436', [scale_about(path_of('x'), sx=1.12, cx=230),
                align_center(fit_y(stemN, -20, 410), 225)], 0x436)
add('uni0437', [fit_y(scale_about(path_of('three'), sx=0.88, cx=260), -15, 405)], 0x437)
add('uni0438', [
    place_left(fit_y(stemN, -30, 405), 20),
    place_right(fit_y(stemN, -30, 405), 500),
    ribbon(qbez((130, 30), (255, 210), (410, 385), 12), [100] * 5 + [88] * 4 + [72] * 4, seed=21),
], 0x438)
add('uni0439', [path_of('uni0438'),
                align_center(fit_y(path_of('breve'), 430, 505), 260)], 0x439)
add('uni043B', [
    place_right(fit_y(stemN, -40, 410), 470),
    bar_at(Tbar, 30, 430, 325, 410),
    place_left(fit_y(clip('l', 40, -70, 340, 600), -20, 410), 20),
], 0x43B)
add('uni043D', [cstem(20, -30, 405, 130), cstem(500, -30, 405, 130, right=True),
                cbar(140, 380, 150, 280, seed=57)], 0x43D)
add('uni0442', [bar_at(Tbar, 30, 430, 330, 410),
                align_center(fit_y(clip('l', 40, -70, 340, 600), -25, 410), 240)], 0x442)
add('uni0444', [path_of('o'), align_center(fit_y(clip('H', 530, -150, 740, 600), -140, 590), 258)], 0x444)
add('uni0446', [cstem(20, -30, 405, 130), cstem(470, -175, 405, 130, right=True),
                cbar(10, 480, -60, 20, seed=55)], 0x446)
add('uni0447', [cstem(20, 170, 405, 130), cstem(480, -30, 405, 130, right=True),
                cbar(10, 400, 140, 260, seed=58)], 0x447)
add('uni0448', [cstem(20, -30, 405, 130), cstem(220, -30, 405, 130),
                cstem(440, -30, 405, 130, right=True),
                cbar(10, 590, -55, 20, seed=56)], 0x448)
add('uni0449', [cstem(20, -30, 405, 130), cstem(220, -30, 405, 130),
                cstem(440, -175, 405, 130, right=True),
                cbar(10, 590, -55, 20, seed=56)], 0x449)
add('uni044D', [mirror(path_of('e'), 560), bar_at(tbar_low, 300, 500, 150, 260)], 0x44D)
add('uni044E', [cstem(30, -30, 405, 130),
                place_left(scale_about(path_of('o'), sx=0.95, sy=0.95, cx=258, cy=185), 180),
                cbar(100, 260, 150, 260, seed=60)], 0x44E)
add('uni044F', [fit_y(mirror(path_of('R'), 700), -25, 405)], 0x44F)
add('uni0451', [path_of('e'),
                align_center(fit_y(path_of('dieresis'), 430, 500), 285)], 0x451)

# =====================================================================
# spacing
# =====================================================================
SPACING = {
    'uni0411': (40, 35), 'uni0413': (40, 35), 'uni0414': (5, 15),
    'uni0416': (0, 10), 'uni0417': (45, 40), 'uni0418': (25, 20),
    'uni0419': (25, 20), 'uni041B': (10, 15), 'uni041F': (40, 35),
    'uni0423': (5, 5), 'uni0424': (45, 40), 'uni0426': (25, 20),
    'uni0427': (30, 25), 'uni0428': (25, 20), 'uni0429': (25, 20),
    'uni042A': (40, 30), 'uni042B': (35, 30), 'uni042C': (40, 35),
    'uni042D': (45, 40), 'uni042E': (30, 25), 'uni042F': (40, 35),
    'uni0401': (40, 35),
    'uni0431': (35, 30), 'uni0432': (45, 40), 'uni0433': (40, 35),
    'uni0434': (15, 15), 'uni0436': (15, 15), 'uni0437': (40, 35),
    'uni0438': (25, 20), 'uni0439': (25, 20), 'uni043A': (30, 25),
    'uni043B': (20, 15), 'uni043D': (40, 35), 'uni043F': (40, 35),
    'uni0442': (40, 35), 'uni0443': (15, 10), 'uni0444': (40, 35),
    'uni0446': (20, 15), 'uni0447': (30, 25), 'uni0448': (25, 20),
    'uni0449': (25, 20), 'uni044A': (40, 35), 'uni044B': (35, 30),
    'uni044C': (40, 35), 'uni044D': (45, 40), 'uni044E': (30, 25),
    'uni044F': (40, 35), 'uni0451': (45, 40),
}
for n in CREATED:
    g = glyf[n]; g.recalcBounds(glyf)
    lsb, rsb = SPACING.get(n, (45, 45))
    dx = int(round(lsb - g.xMin))
    if dx:
        p = path_of(n).transform(translateX=dx)
        pen = TTGlyphPen(glyf)
        p.draw(pen)
        glyf[n] = pen.glyph()
        glyf[n].recalcBounds(glyf)
    g = glyf[n]
    hmtx[n] = (g.xMax - g.xMin + lsb + rsb, lsb)

font['head'].xMin = -260
font['head'].yMin = -405
font['head'].xMax = 1150
font['head'].yMax = 900
for rec in font['name'].names:
    if rec.nameID == 1:
        rec.string = 'Arnova ITC RU'
    elif rec.nameID == 4:
        rec.string = 'Arnova ITC RU Regular'
    elif rec.nameID == 6:
        rec.string = 'ArnovaITCRU-Regular'
    elif rec.nameID == 16:
        rec.string = 'Arnova ITC RU'
font.save(OUT)
print('saved', OUT, len(font.getGlyphOrder()), 'glyphs, created', len(CREATED))
