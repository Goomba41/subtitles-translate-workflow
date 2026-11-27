import math
import pathops
from fontTools.ttLib import TTFont
from fontTools.pens.ttGlyphPen import TTGlyphPen

SRC = '../../../fonts/Paper Johnny Eins.ttf'
OUT = '../../../fonts/PaperJohnnyEinsRU.ttf'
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


def rect(x0, y0, x1, y1):
    p = pathops.Path()
    p.moveTo(x0, y0); p.lineTo(x1, y0); p.lineTo(x1, y1); p.lineTo(x0, y1); p.close()
    return p


def vstem(x, y0=0, y1=CAP, w=150):
    p = pathops.Path()
    p.moveTo(x, y0 + 8); p.lineTo(x + w, y0 - 8)
    p.lineTo(x + w, y1 + 8); p.lineTo(x, y1 - 8); p.close()
    return p


def hbar(x0, x1, y, h=150):
    p = pathops.Path()
    p.moveTo(x0, y - 6); p.lineTo(x1, y + 6)
    p.lineTo(x1, y + h + 6); p.lineTo(x0, y + h - 6); p.close()
    return p


def diag(x0, y0, x1, y1, w=150):
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    nx, ny = -dy / L * w / 2, dx / L * w / 2
    p = pathops.Path()
    p.moveTo(x0 + nx, y0 + ny)
    p.lineTo(x1 + nx, y1 + ny)
    p.lineTo(x1 - nx, y1 - ny)
    p.lineTo(x0 - nx, y0 - ny)
    p.close()
    return p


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
# Б = b + top bar
add('uni0411', [path_of('b'), rect(50, 590, 570, 750)], 600, 0x411)
# Г
add('uni0413', [vstem(50), hbar(50, 450, 590, 150)], 480, 0x413)
# Д
add('uni0414', [diag(60, 0, 300, 700, 150), rect(480, 0, 630, 740), rect(60, 590, 630, 740),
                rect(60, 0, 630, 150), rect(60, -110, 160, 50), rect(530, -110, 630, 50)], 700, 0x414)
# Ж
add('uni0416', [rect(300, 0, 450, 740),
                diag(50, 0, 700, 740, 140), diag(50, 740, 700, 0, 140)], 800, 0x416)
# З = three scaled
copy('three', 'uni0417', 0x417, 500, {'scaleX': 0.95, 'scaleY': 0.974})
# И
add('uni0418', [rect(50, 0, 200, 740), rect(450, 0, 600, 740), diag(140, 0, 510, 740, 150)], 650, 0x418)
# Й = И + breve
add('uni0419', [path_of('uni0418'),
                transformed('breve', scaleX=0.65, scaleY=0.65, translateX=200, translateY=420)], 650, 0x419)
# Л
add('uni041B', [diag(60, 0, 300, 700, 150), rect(450, 0, 600, 740), rect(60, 590, 600, 740)], 620, 0x41B)
# У
tail = pathops.Path(); tail.moveTo(300, 430); tail.quadTo(300, 120, 140, 20); tail.stroke(120, 0, 0, 4)
add('uni0423', [diag(60, 740, 300, 430, 140), diag(540, 740, 300, 430, 140), tail], 640, 0x423)
# П
add('uni041F', [vstem(50, 0, 740), vstem(450, 0, 740), hbar(50, 600, 590, 150)], 620, 0x41F)
# Ф
add('uni0424', [path_of('O'), rect(255, -100, 355, 840)], 750, 0x424)
# Ц
add('uni0426', [vstem(50, 0, 740), vstem(400, 0, 740), hbar(50, 550, 0, 150),
                rect(550, -150, 700, 120)], 700, 0x426)
# Ч
add('uni0427', [vstem(50, 400, 740), vstem(400, 0, 740), hbar(50, 550, 400, 150)], 600, 0x427)
# Ш
add('uni0428', [vstem(50, 0, 740), vstem(300, 0, 740), vstem(550, 0, 740), hbar(50, 700, 0, 150)], 780, 0x428)
# Щ
add('uni0429', [vstem(50, 0, 740), vstem(300, 0, 740), vstem(550, 0, 740),
                hbar(50, 700, 0, 150), rect(700, -150, 850, 120)], 850, 0x429)
# Ъ
add('uni042A', [path_of('b'), rect(50, 590, 610, 750)], 650, 0x42A)
# Ы
add('uni042B', [path_of('b'), rect(650, 0, 800, 740)], 800, 0x42B)
# Ь
copy('b', 'uni042C', 0x42C, 560)
# Э = C mirrored + bar
add('uni042D', [rect(400, 0, 500, 740), rect(150, 590, 500, 740), rect(150, 0, 500, 150), rect(250, 300, 500, 450)], 540, 0x42D)
# Ю
add('uni042E', [rect(50, 0, 200, 740), transformed('O', translateX=200),
                rect(200, 300, 350, 450)], 850, 0x42E)
# Я = R mirrored
copy('R', 'uni042F', 0x42F, 600, {'scaleX': -1, 'translateX': 600})
# Ё = E + dieresis
add('uni0401', [path_of('E'),
                transformed('dieresis', scaleX=0.55, scaleY=0.55, translateX=120, translateY=440)], 479, 0x401)

# ---------- lower case ----------
for src, name, cp, adv in [
    ('a', 'uni0430', 0x430, 575), ('e', 'uni0435', 0x435, 600),
    ('o', 'uni043E', 0x43E, 532), ('p', 'uni0440', 0x440, 590),
    ('c', 'uni0441', 0x441, 520), ('x', 'uni0445', 0x445, 620),
    ('k', 'uni043A', 0x43A, 570), ('m', 'uni043C', 0x43C, 750),
]:
    copy(src, name, cp, adv)

# б = b + hook
hook = pathops.Path(); hook.moveTo(70, 700); hook.quadTo(-50, 700, -60, 600); hook.stroke(90, 0, 0, 4)
add('uni0431', [path_of('b'), hook], 610, 0x431)
# в = B scaled
copy('B', 'uni0432', 0x432, 520, {'scaleX': 0.88, 'scaleY': 0.73})
# г
add('uni0433', [vstem(50, 0, XH, 120), hbar(50, 380, 420, 120)], 420, 0x433)
# д = a + bottom bar/legs
add('uni0434', [path_of('a'), rect(30, 0, 540, 120), rect(40, -110, 130, 20), rect(450, -110, 540, 20)], 520, 0x434)
# ж
add('uni0436', [rect(250, 0, 350, XH),
                diag(50, 0, 550, XH, 110), diag(50, XH, 550, 0, 110)], 620, 0x436)
# з = three scaled
copy('three', 'uni0437', 0x437, 430, {'scaleX': 0.85, 'scaleY': 0.71})
# и
add('uni0438', [rect(50, 0, 170, XH), rect(350, 0, 470, XH), diag(130, 0, 390, XH, 120)], 520, 0x438)
# й = и + breve
add('uni0439', [path_of('uni0438'),
                transformed('breve', scaleX=0.55, scaleY=0.55, translateX=130, translateY=250)], 520, 0x439)
# л
add('uni043B', [diag(40, 0, 240, 480, 120), rect(380, 0, 500, XH), rect(40, 420, 500, XH)], 500, 0x43B)
# н
add('uni043D', [vstem(50, 0, XH, 120), vstem(380, 0, XH, 120), hbar(50, 500, 200, 110)], 520, 0x43D)
# п
add('uni043F', [vstem(50, 0, XH, 120), vstem(380, 0, XH, 120), hbar(50, 500, 420, 120)], 520, 0x43F)
# т
add('uni0442', [rect(50, 420, 460, 540), rect(210, 0, 330, 540)], 480, 0x442)
# у
tail2 = pathops.Path(); tail2.moveTo(300, 300); tail2.quadTo(300, -30, 160, -170); tail2.stroke(110, 0, 0, 4)
add('uni0443', [diag(60, XH, 300, 300, 120), diag(540, XH, 300, 300, 120), tail2], 590, 0x443)
# ф
add('uni0444', [path_of('o'), rect(215, -250, 305, 700)], 600, 0x444)
# ц
add('uni0446', [vstem(50, 0, XH, 120), vstem(330, 0, XH, 120), hbar(50, 450, 0, 120),
                rect(450, -150, 570, 100)], 550, 0x446)
# ч
add('uni0447', [vstem(50, 300, XH, 120), vstem(330, 0, XH, 120), hbar(50, 450, 300, 120)], 500, 0x447)
# ш
add('uni0448', [vstem(50, 0, XH, 120), vstem(260, 0, XH, 120), vstem(470, 0, XH, 120),
                hbar(50, 590, 0, 120)], 680, 0x448)
# щ
add('uni0449', [vstem(50, 0, XH, 120), vstem(260, 0, XH, 120), vstem(470, 0, XH, 120),
                hbar(50, 590, 0, 120), rect(590, -150, 720, 100)], 750, 0x449)
# ь = b с обрезанным ascender
b = path_of('b')
if not b.clockwise:
    b.reverse()
clip = rect(0, XH, 700, 900)
if not clip.clockwise:
    clip.reverse()
pen = TTGlyphPen(glyf)
pathops.difference([b], [clip], pen)
g = pen.glyph(); glyf['uni044C'] = g; g.recalcBounds(glyf); hmtx['uni044C'] = (520, g.xMin)
for t in font['cmap'].tables:
    if t.format in (4, 12):
        t.cmap[0x44C] = 'uni044C'
# ъ = ь + top bar
add('uni044A', [path_of('uni044C'), rect(50, 410, 520, 540)], 520, 0x44A)
# ы = ь + stem
add('uni044B', [path_of('uni044C'), rect(600, 0, 730, XH)], 650, 0x44B)
# э = e mirrored + bar
add('uni044D', [rect(330, 0, 450, XH), rect(150, 420, 450, XH), rect(150, 0, 450, 120), rect(220, 220, 450, 340)], 450, 0x44D)
# ю
add('uni044E', [rect(50, 0, 170, XH), transformed('o', translateX=150),
                rect(150, 200, 280, 330)], 700, 0x44E)
# я = r mirrored
copy('R', 'uni044F', 0x44F, 500, {'scaleX': -1, 'scaleY': XH/752, 'translateX': 600})
# ё = e + dieresis
add('uni0451', [path_of('e'),
                transformed('dieresis', scaleX=0.45, scaleY=0.45, translateX=180, translateY=300)], 600, 0x451)

# ---------- finalize ----------
order = font.getGlyphOrder()
for cp, name in sorted([(cp, name) for name, cp in []]):
    pass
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
