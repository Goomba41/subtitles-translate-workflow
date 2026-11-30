import math
import pathops
from fontTools.ttLib import TTFont
from fontTools.pens.ttGlyphPen import TTGlyphPen

SRC = '../../../materials/fonts/Paper Johnny Eins.ttf'
OUT = '../../../materials/fonts/PaperJohnnyEinsRU.ttf'
CAP = 740
XH = 540

font = TTFont(SRC)
glyf = font['glyf']
hmtx = font['hmtx']


def path_of(name):
    p = pathops.Path()
    glyf[name].draw(p.getPen(), glyf)
    return p


def transformed(name, **kw):
    p = path_of(name)
    return p.transform(**kw)


def wobble(seed):
    """Детерминированная «ручная» неровность в диапазоне -6..6."""
    return ((seed * 1103515245 + 12345) >> 16) % 13 - 6


def rect(x0, y0, x1, y1):
    """Прямоугольник в стиле оригинала: углы чуть «гуляют», срезы косые."""
    a = wobble(int(x0) + int(y1) * 3) * 3
    b = wobble(int(x1) + int(y0) * 5) * 3
    c = wobble(int(x0) * 7 + int(y0)) * 3
    d = wobble(int(x1) * 11 + int(y1)) * 3
    p = pathops.Path()
    p.moveTo(x0 + c, y0 - 7 + a)
    p.lineTo(x1 - d, y0 + 6 + b)
    p.lineTo(x1 + a, y1 - 6 + c)
    p.lineTo(x0 - b, y1 + 8 + d)
    p.close()
    return p


def vstem(x, y0=0, y1=CAP, w=150):
    """Стойка с наклоном и срезанным верхним правым углом."""
    s = wobble(int(x) + int(y1)) * 3
    t = wobble(int(x) * 3 + int(y0)) * 3
    b = wobble(int(x) + int(y1) * 5) * 3
    c = 30 + abs(wobble(int(x) * 5 + int(y1))) * 2
    p = pathops.Path()
    p.moveTo(x + b, y0 - 8)
    p.lineTo(x + w - t, y0 + 7)
    p.lineTo(x + w + s, y1 - c)
    p.lineTo(x + w + s - c, y1 + 9)
    p.lineTo(x + 2 + t, y1 + 9 + t * 0.5)
    p.close()
    return p


def hbar(x0, x1, y, h=150):
    """Планка с наклоном и срезанным нижним правым углом."""
    r = wobble(int(x0) + int(y)) * 3
    c = 30 + abs(wobble(int(x1) * 3 + int(y))) * 2
    p = pathops.Path()
    p.moveTo(x0 + c, y - 7)
    p.lineTo(x1, y + r - 5)
    p.lineTo(x1, y + h + r - c)
    p.lineTo(x1 - c, y + h + r + 9)
    p.lineTo(x0, y + h + 6)
    p.close()
    return p


def diag(x0, y0, x1, y1, w=150):
    """Диагональ с лёгким сужением и косыми срезами."""
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    nx, ny = -dy / L, dx / L
    w0 = w / 2 + wobble(int(x0) + int(y0)) * 1.8
    w1 = w / 2 + wobble(int(x1) + int(y1)) * 1.8
    p = pathops.Path()
    p.moveTo(x0 + nx * w0, y0 + ny * w0)
    p.lineTo(x1 + nx * w1, y1 + ny * w1)
    p.lineTo(x1 - nx * w1, y1 - ny * w1)
    p.lineTo(x0 - nx * w0, y0 - ny * w0)
    p.close()
    return p


def stroke(points, w, cap=0, join=0, miter=4):
    """Сглаженная ломаная с толщиной: [(x,y), ('q',cx,cy,x,y), ...]."""
    p = pathops.Path()
    x, y = points[0]
    p.moveTo(x, y)
    for seg in points[1:]:
        if seg[0] == 'q':
            p.quadTo(seg[1], seg[2], seg[3], seg[4])
        else:
            p.lineTo(seg[0], seg[1])
    p.stroke(w, cap, join, miter)
    return p


def unite(contours):
    """Объединение фигур с сохранением внутренних счётчиков."""
    for p in contours:
        if not p.clockwise:
            p.reverse()
    out = pathops.Path()
    pathops.union(contours, out.getPen())
    return out


def cut(a, b):
    """a минус b, счётчики a сохраняются."""
    if not b.clockwise:
        b.reverse()
    out = pathops.Path()
    pathops.difference([a], [b], out.getPen())
    return out


def space(name, lsb=50, rsb=50):
    """Выровнять апроши по ритму исходной латиницы (lsb/rsb = 50)."""
    g = glyf[name]
    g.recalcBounds(glyf)
    dx = int(round(lsb - g.xMin))
    if dx:
        p = path_of(name).transform(translateX=dx)
        pen = TTGlyphPen(glyf)
        p.draw(pen)
        g = pen.glyph()
        glyf[name] = g
        g.recalcBounds(glyf)
    hmtx[name] = (g.xMax - g.xMin + lsb + rsb, g.xMin)


def upper_bowl():
    """Чаша для верхнего регистра: по x-height, стойка выше неё."""
    outer = pathops.Path()
    outer.moveTo(180, 0)
    outer.lineTo(455, 0)
    outer.lineTo(465, 525)
    outer.lineTo(180, 540)
    outer.close()
    inner = pathops.Path()
    inner.moveTo(190, 110)
    inner.lineTo(360, 110)
    inner.lineTo(365, 420)
    inner.lineTo(190, 430)
    inner.close()
    return cut(outer, inner)


def small_bowl():
    """Угловатая чаша для ь/ъ/ы: ниже стойки, стойка образует линию над ней.
    Пропорции счётчика — как у чаш оригинала, но высота меньше x-height."""
    outer = pathops.Path()
    outer.moveTo(180, 0)
    outer.lineTo(455, 0)
    outer.lineTo(465, 375)
    outer.lineTo(180, 390)
    outer.close()
    inner = pathops.Path()
    inner.moveTo(190, 100)
    inner.lineTo(360, 100)
    inner.lineTo(365, 285)
    inner.lineTo(190, 300)
    inner.close()
    return cut(outer, inner)


def add(name, contours, adv, cp):
    for p in contours:
        if not p.clockwise:
            p.reverse()
    pen = TTGlyphPen(glyf)
    if len(contours) == 1:
        contours[0].draw(pen)
    else:
        pathops.union(contours, pen)
    g = pen.glyph()
    glyf[name] = g
    g.recalcBounds(glyf)
    hmtx[name] = (adv, g.xMin)
    for t in font['cmap'].tables:
        if t.format in (4, 12):
            t.cmap[cp] = name
    return g


def copy(src, name, cp, adv=None, transform=None):
    p = path_of(src)
    if transform:
        p = p.transform(**transform)
    return add(name, [p], adv if adv is not None else hmtx[src][0], cp)


# ---------- direct copies ----------
direct = [
    ('A', 'uni0410', 0x410, 650),
    ('B', 'uni0412', 0x412, 590),
    ('E', 'uni0415', 0x415, 479),
    ('K', 'uni041A', 0x41A, 597),
    ('M', 'uni041C', 0x41C, 695),
    ('H', 'uni041D', 0x41D, 572),
    ('O', 'uni041E', 0x41E, 599),
    ('P', 'uni0420', 0x420, 554),
    ('C', 'uni0421', 0x421, 476),
    ('T', 'uni0422', 0x422, 652),
    ('X', 'uni0425', 0x425, 647),
]
for src, name, cp, adv in direct:
    copy(src, name, cp, adv)

# ---------- upper case custom ----------
# Б = b + верхняя планка вправо
add('uni0411', [unite([path_of('b'), rect(50, 590, 600, 750)])], 620, 0x411)
# Г
add('uni0413', [vstem(50), hbar(50, 450, 590, 150)], 480, 0x413)
# Д: широкая нижняя планка с ножками, диагональ слева
add('uni0414', [unite([
    rect(110, 600, 660, 740),      # верхняя планка
    rect(520, 0, 660, 680),        # правая стойка
    diag(165, 610, 90, 30, 150),   # левая диагональ
    rect(0, -130, 740, 20),        # нижняя планка + ножки
])], 760, 0x414)
# Ж: центральная стойка + две диагонали
add('uni0416', [unite([
    rect(300, 0, 450, 740),
    diag(50, 0, 700, 740, 140),
    diag(50, 740, 700, 0, 140),
])], 800, 0x416)
# З = "3"
three = stroke([(120, 700), ('q', 420, 700, 420, 560), ('q', 420, 420, 160, 370),
                ('q', 420, 320, 420, 180), ('q', 420, 40, 120, 30)], 150)
add('uni0417', [three], 520, 0x417)
# И
add('uni0418', [unite([rect(50, 0, 200, 740), rect(450, 0, 600, 740),
                       diag(140, 0, 510, 740, 150)])], 650, 0x418)
# Й = И + breve
add('uni0419', [unite([path_of('uni0418'),
                       transformed('breve', scaleX=0.65, scaleY=0.65,
                                   translateX=200, translateY=420)])], 650, 0x419)
# Л
add('uni041B', [unite([diag(60, 0, 300, 700, 150), rect(450, 0, 600, 740),
                       rect(60, 590, 600, 740)])], 620, 0x41B)
# У: плечи сходятся НА базовой линии, хвост уходит ниже
u_tail = stroke([(345, 80), ('q', 330, -110, 150, -230)], 140)
add('uni0423', [unite([diag(70, 740, 320, 10, 150),
                       diag(550, 740, 320, 10, 150), u_tail])], 640, 0x423)
# П
add('uni041F', [unite([vstem(50, 0, 740), vstem(450, 0, 740),
                       hbar(50, 600, 590, 150)])], 620, 0x41F)
# Ф: стойка по центру, два счётчика
add('uni0424', [unite([path_of('O'), rect(255, -100, 355, 840)])], 750, 0x424)
# Ц
add('uni0426', [unite([vstem(50, 0, 740), vstem(400, 0, 740), hbar(50, 550, 0, 150),
                       rect(550, -150, 700, 120)])], 700, 0x426)
# Ч
add('uni0427', [unite([vstem(50, 400, 740), vstem(400, 0, 740),
                       hbar(50, 550, 400, 150)])], 600, 0x427)
# Ш
add('uni0428', [unite([vstem(50, 0, 740), vstem(300, 0, 740), vstem(550, 0, 740),
                       hbar(50, 700, 0, 150)])], 780, 0x428)
# Щ
add('uni0429', [unite([vstem(50, 0, 740), vstem(300, 0, 740), vstem(550, 0, 740),
                       hbar(50, 700, 0, 150), rect(700, -150, 850, 120)])], 850, 0x429)
# Ь = стойка на всю высоту + округлая чаша по x-height
add('uni042C', [unite([rect(50, 0, 190, 740), upper_bowl()])], 540, 0x42C)
# Ъ = Ь + планка на уровне x-height
add('uni042A', [unite([rect(50, 0, 190, 740), upper_bowl(),
                       rect(-40, 590, 190, 740)])], 560, 0x42A)
# Ы = Ь + правая стойка
add('uni042B', [unite([rect(50, 0, 190, 740), upper_bowl(),
                       rect(520, 0, 660, 740)])], 710, 0x42B)
# Э = зеркальная E с язычком
add('uni042D', [unite([rect(290, 0, 390, 740), rect(50, 590, 390, 740),
                       rect(50, 0, 390, 150), rect(90, 300, 390, 450)])], 440, 0x42D)
# Ю
add('uni042E', [unite([rect(50, 0, 200, 740), transformed('O', translateX=200),
                       rect(200, 300, 350, 450)])], 850, 0x42E)
# Я = R mirrored
copy('R', 'uni042F', 0x42F, 600, {'scaleX': -1, 'translateX': 600})
# Ё = E + dieresis
add('uni0401', [unite([path_of('E'),
                       transformed('dieresis', scaleX=0.55, scaleY=0.55,
                                   translateX=120, translateY=440)])], 479, 0x401)

# ---------- lower case ----------
for src, name, cp, adv in [
    ('a', 'uni0430', 0x430, 575), ('e', 'uni0435', 0x435, 600),
    ('o', 'uni043E', 0x43E, 532), ('p', 'uni0440', 0x440, 590),
    ('c', 'uni0441', 0x441, 520), ('x', 'uni0445', 0x445, 620),
    ('k', 'uni043A', 0x43A, 570), ('m', 'uni043C', 0x43C, 750),
]:
    copy(src, name, cp, adv)

# ь = стойка + округлая чаша (не прямоугольная, как у b)
add('uni044C', [unite([rect(50, 0, 190, XH), small_bowl()])], 540, 0x44C)
# б = b + флажок вправо наверху
be_flag = stroke([(160, 680), ('q', 330, 705, 480, 680)], 120)
add('uni0431', [unite([path_of('b'), be_flag])], 610, 0x431)
# в = B scaled
copy('B', 'uni0432', 0x432, 520, {'scaleX': 0.88, 'scaleY': 0.73})
# г
add('uni0433', [unite([vstem(50, 0, XH, 120), hbar(50, 380, 420, 120)])], 420, 0x433)
# д: та же схема, что у Д
add('uni0434', [unite([
    rect(70, 420, 470, 540),
    rect(350, 0, 470, 440),
    diag(120, 430, 70, 20, 120),
    rect(0, -110, 530, 10),
])], 550, 0x434)
# ж
add('uni0436', [unite([rect(250, 0, 350, XH),
                       diag(50, 0, 550, XH, 110),
                       diag(50, XH, 550, 0, 110)])], 620, 0x436)
# з = "3" по x-height
three2 = stroke([(120, 520), ('q', 380, 520, 380, 410), ('q', 380, 300, 150, 270),
                 ('q', 380, 240, 380, 130), ('q', 380, 20, 120, 20)], 120)
add('uni0437', [three2], 430, 0x437)
# и
add('uni0438', [unite([rect(50, 0, 170, XH), rect(350, 0, 470, XH),
                       diag(130, 0, 390, XH, 120)])], 520, 0x438)
# й = и + breve
add('uni0439', [unite([path_of('uni0438'),
                       transformed('breve', scaleX=0.55, scaleY=0.55,
                                   translateX=130, translateY=250)])], 520, 0x439)
# л
add('uni043B', [unite([diag(40, 0, 240, 480, 120), rect(380, 0, 500, XH),
                       rect(40, 420, 500, XH)])], 500, 0x43B)
# н
add('uni043D', [unite([vstem(50, 0, XH, 120), vstem(380, 0, XH, 120),
                       hbar(50, 500, 200, 110)])], 520, 0x43D)
# п
add('uni043F', [unite([vstem(50, 0, XH, 120), vstem(380, 0, XH, 120),
                       hbar(50, 500, 420, 120)])], 520, 0x43F)
# т: маленькая T
add('uni0442', [unite([rect(50, 420, 460, 540), rect(210, 0, 330, 540)])], 480, 0x442)
# у: плечи на базовой линии, хвост ниже
u_tail2 = stroke([(310, 70), ('q', 300, -110, 140, -240)], 120)
add('uni0443', [unite([diag(60, XH, 300, 10, 130),
                       diag(530, XH, 300, 10, 130), u_tail2])], 590, 0x443)
# ф
add('uni0444', [unite([path_of('o'), rect(215, -250, 305, 700)])], 600, 0x444)
# ц
add('uni0446', [unite([vstem(50, 0, XH, 120), vstem(330, 0, XH, 120),
                       hbar(50, 450, 0, 120), rect(450, -150, 570, 100)])], 550, 0x446)
# ч
add('uni0447', [unite([vstem(50, 300, XH, 120), vstem(330, 0, XH, 120),
                       hbar(50, 450, 300, 120)])], 500, 0x447)
# ш
add('uni0448', [unite([vstem(50, 0, XH, 120), vstem(260, 0, XH, 120),
                       vstem(470, 0, XH, 120), hbar(50, 590, 0, 120)])], 680, 0x448)
# щ
add('uni0449', [unite([vstem(50, 0, XH, 120), vstem(260, 0, XH, 120),
                       vstem(470, 0, XH, 120), hbar(50, 590, 0, 120),
                       rect(590, -150, 720, 100)])], 750, 0x449)
# ъ = ь + тонкая планка на уровне x-height
add('uni044A', [unite([rect(50, 0, 190, XH), small_bowl(),
                       rect(-40, 450, 190, XH)])], 560, 0x44A)
# ы = ь + правая стойка
add('uni044B', [unite([rect(50, 0, 190, XH), small_bowl(),
                       rect(520, 0, 660, XH)])], 710, 0x44B)
# э = зеркальная e с язычком
add('uni044D', [unite([rect(230, 0, 350, XH), rect(50, 420, 350, XH),
                       rect(50, 0, 350, 120), rect(90, 220, 350, 340)])], 400, 0x44D)
# ю
add('uni044E', [unite([rect(50, 0, 170, XH), transformed('o', translateX=150),
                       rect(150, 200, 280, 330)])], 700, 0x44E)
# я = R mirrored, по x-height
copy('R', 'uni044F', 0x44F, 520, {'scaleX': -0.85, 'scaleY': XH / 752, 'translateX': 520})
# ё = e + dieresis
add('uni0451', [unite([path_of('e'),
                       transformed('dieresis', scaleX=0.45, scaleY=0.45,
                                   translateX=180, translateY=300)])], 600, 0x451)

# ---------- optical spacing ----------
# Ритм исходной латиницы: почти у всех букв lsb/rsb = 50,
# у диагональных (T, V, X, Y) — 30. Выравниваем кириллицу по этому же ритму.
SPACING = {
    'uni0411': (50, 50), 'uni0413': (50, 50), 'uni0414': (50, 50),
    'uni0416': (30, 30), 'uni0417': (50, 50), 'uni0418': (50, 50),
    'uni0419': (50, 50), 'uni041B': (50, 50), 'uni0423': (30, 30),
    'uni041F': (50, 50), 'uni0424': (50, 50), 'uni0426': (50, 50),
    'uni0427': (50, 50), 'uni0428': (50, 50), 'uni0429': (50, 50),
    'uni042C': (50, 50), 'uni042A': (50, 50), 'uni042B': (50, 50),
    'uni042D': (50, 50), 'uni042E': (50, 50), 'uni042F': (50, 50),
    'uni0401': (50, 50),
    'uni044C': (50, 50), 'uni0431': (50, 50), 'uni0432': (50, 50),
    'uni0433': (50, 50), 'uni0434': (50, 50), 'uni0436': (30, 30),
    'uni0437': (50, 50), 'uni0438': (50, 50), 'uni0439': (50, 50),
    'uni043B': (50, 50), 'uni043D': (50, 50), 'uni043F': (50, 50),
    'uni0442': (50, 50), 'uni0443': (30, 30), 'uni0444': (50, 50),
    'uni0446': (50, 50), 'uni0447': (50, 50), 'uni0448': (50, 50),
    'uni0449': (50, 50), 'uni044A': (50, 50), 'uni044B': (50, 50),
    'uni044D': (50, 50), 'uni044E': (50, 50), 'uni044F': (50, 50),
    'uni0451': (50, 50),
}
for _name, (_lsb, _rsb) in SPACING.items():
    space(_name, _lsb, _rsb)

# ---------- finalize ----------
order = font.getGlyphOrder()
new_names = [n for n in glyf.glyphs if n not in order]
font.setGlyphOrder(order + sorted(new_names))
font['maxp'].numGlyphs = len(font.getGlyphOrder())
font['head'].xMin = 0
font['head'].yMin = -400
font['head'].xMax = 1200
font['head'].yMax = 1100

for rec in font['name'].names:
    if rec.nameID == 1:
        rec.string = 'Paper Johnny Eins RU'
    elif rec.nameID == 4:
        rec.string = 'Paper Johnny Eins RU Regular'
    elif rec.nameID == 6:
        rec.string = 'PaperJohnnyEinsRU-Regular'
    elif rec.nameID == 16:
        rec.string = 'Paper Johnny Eins RU'

font.save(OUT)
print('saved', OUT, len(font.getGlyphOrder()), 'glyphs')
