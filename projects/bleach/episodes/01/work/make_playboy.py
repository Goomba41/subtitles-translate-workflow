#!/usr/bin/env python3
"""International Playboy RU — кириллица из элементов оригинала.

Источник: projects/bleach/materials/fonts/playboy_edit.ttf (UPM 1000, латиница 1:1).
Вывод:   projects/bleach/materials/fonts/PlayboyRU.ttf

Принцип: латинские глифы копируются без изменений; кириллица собирается из
органических фрагментов оригинала (стойки H/E/b/l, чаши o/b, дуги n, ножки V)
и маркерных штрихов той же толщины (~96 ед.).  Новые «малые прописные» (н, п,
г, т, д, ц, ...) получаются сжатием прописной и обратным расширением контура
до той же толщины штриха, поэтому не выглядят синтетическими.
"""
import pathops
from fontTools.ttLib import TTFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen

SRC = 'projects/bleach/materials/fonts/playboy_edit.ttf'
OUT = 'projects/bleach/materials/fonts/PlayboyRU.ttf'

font = TTFont(SRC)
src = TTFont(SRC)
glyf = font['glyf']
hmtx = font['hmtx']
sglyf = src['glyf']
smap = src.getBestCmap()
CREATED = []

# ---------------------------------------------------------------- geometry
BASE = 100
XTOP = 505
CAPTOP = 700
EXP = 34          # расширение контура: возвращает маркерную толщину
W = 94            # толщина штриха для новых перекладин/диагоналей


def path_of(name):
    p = pathops.Path()
    sglyf[name].draw(p.getPen(), sglyf)
    return p


def rect(x0, y0, x1, y1):
    p = pathops.Path()
    p.moveTo(x0, y0); p.lineTo(x1, y0); p.lineTo(x1, y1); p.lineTo(x0, y1); p.close()
    return p


def norm(p):
    q = pathops.Path()
    pathops.union([p], q.getPen(), fix_winding=True)
    return q


def unite(paths):
    paths = [norm(p) for p in paths if p is not None]
    if not paths:
        return None
    if len(paths) == 1:
        return paths[0]
    o = pathops.Path()
    pathops.union(paths, o.getPen(), fix_winding=True)
    return o


def inter(a, b):
    o = pathops.Path()
    pathops.intersection([a], [b], o.getPen(), fix_winding=True)
    return o


def cut(a, b):
    o = pathops.Path()
    pathops.difference([a], [b], o.getPen(), fix_winding=True)
    return o


def clip(name, x0, y0, x1, y1):
    return inter(path_of(name), rect(x0, y0, x1, y1))


def move(p, dx=0, dy=0):
    return p.transform(translateX=dx, translateY=dy)


def scale_about(p, sx=1.0, sy=1.0, cx=0.0, cy=0.0):
    return p.transform(scaleX=sx, scaleY=sy,
                       translateX=cx - cx * sx, translateY=cy - cy * sy)


def fit(p, x0, x1, y0, y1):
    b = p.bounds
    sx = (x1 - x0) / (b[2] - b[0])
    sy = (y1 - y0) / (b[3] - b[1])
    return p.transform(scaleX=sx, scaleY=sy,
                       translateX=x0 - b[0] * sx,
                       translateY=y0 - b[1] * sy)


def mirror(p, axis):
    return p.transform(scaleX=-1, translateX=2 * axis)


def expand(p, w=EXP):
    band = pathops.Path()
    p.draw(band.getPen())
    band.stroke(w, pathops.LineCap.ROUND_CAP,
                pathops.LineJoin.ROUND_JOIN, 4)
    band.convertConicsToQuads(0.2)
    return unite([p, band])


def wob(seed, amp=3):
    v = (int(seed) * 1103515245 + 12345) & 0x7fffffff
    return ((v >> 16) % (2 * amp + 1)) - amp


def mark(pts, w=W, seed=0, amp=3):
    """Кистевой штрих по скелету: круглые концы, лёгкая неровность."""
    p = pathops.Path()
    xs = []
    for i, (x, y) in enumerate(pts):
        xs.append((x + wob(seed + i * 7, amp), y + wob(seed + i * 11 + 3, amp)))
    p.moveTo(*xs[0])
    for x, y in xs[1:]:
        p.lineTo(x, y)
    p.stroke(w, pathops.LineCap.ROUND_CAP,
             pathops.LineJoin.ROUND_JOIN, 4)
    p.convertConicsToQuads(0.2)
    return p


def bar(x0, x1, y, w=W, seed=0, bow=4):
    return mark([(x0, y + wob(seed, 2)),
                 ((x0 + x1) / 2, y + bow + wob(seed + 5, 2)),
                 (x1, y - wob(seed + 9, 2))], w=w, seed=seed)


def diag(x0, y0, x1, y1, w=W, seed=0):
    return mark([(x0, y0), ((x0 + x1) / 2, (y0 + y1) / 2), (x1, y1)],
                w=w, seed=seed, amp=2)


def smallcap(p, x0, x1, top=XTOP, bot=115, exp=EXP, width=None):
    """Сжать прописную до строчной и вернуть толщину обратным расширением."""
    b = p.bounds
    if width is None:
        width = (b[2] - b[0]) * (top - bot - exp) / (b[3] - b[1])
    q = fit(p, x0 + exp / 2, x0 + width - exp / 2,
            bot + exp / 2, top - exp / 2)
    return expand(q, exp), q.bounds


def add(name, p, cp, adv=None, lsb=30, rsb=26, bounce=True):
    b = p.bounds
    dx = lsb - b[0]
    dy = 0
    if bounce:
        dy = ((cp * 37 + 11) % 19) - 9
    p = move(p, dx, dy)
    b = p.bounds
    if adv is None:
        adv = int(round(b[2] + rsb))
    pen = TTGlyphPen(glyf)
    p.convertConicsToQuads(0.2)
    p.draw(Cu2QuPen(pen, 0.35))
    g = pen.glyph()
    glyf[name] = g
    g.recalcBounds(glyf)
    hmtx[name] = (adv, g.xMin)
    for t in font['cmap'].tables:
        if t.format in (4, 12):
            t.cmap[cp] = name
    CREATED.append(name)
    return g


def copy_glyph(srcname, name, cp, adv=None):
    g = glyf[srcname]
    glyf[name] = g
    hmtx[name] = hmtx[srcname]
    for t in font['cmap'].tables:
        if t.format in (4, 12):
            t.cmap[cp] = name
    CREATED.append(name)
    return g


# ---------------------------------------------------------------- прямые копии
DIRECT = [
    ('A', 'uni0410', 0x410), ('B', 'uni0412', 0x412),
    ('E', 'uni0415', 0x415), ('K', 'uni041A', 0x41A),
    ('M', 'uni041C', 0x41C), ('H', 'uni041D', 0x41D),
    ('O', 'uni041E', 0x41E), ('P', 'uni0420', 0x420),
    ('C', 'uni0421', 0x421), ('T', 'uni0422', 0x422),
    ('X', 'uni0425', 0x425),
    ('a', 'uni0430', 0x430), ('e', 'uni0435', 0x435),
    ('o', 'uni043E', 0x43E), ('p', 'uni0440', 0x440),
    ('c', 'uni0441', 0x441), ('x', 'uni0445', 0x445),
    ('k', 'uni043A', 0x43A), ('m', 'uni043C', 0x43C),
    ('y', 'uni0443', 0x443), ('six', 'uni0431', 0x431),
]
for s, n, cp in DIRECT:
    copy_glyph(s, n, cp)

# ---------------------------------------------------------------- П
H = path_of('H')
Hb = H.bounds
midbar = rect(150, 280, 350, 445)
Pbase = cut(H, midbar)                      # H без перекладины
Ptop = bar(80, 450, 655, w=W, seed=11)  # верхняя планка между стойками
PI = unite([Pbase, Ptop])

# ---------------------------------------------------------------- Ц
TSE = unite([Lstem, Etop, hook_stem(450, 700, -100, 120, w=94, seed=23)])

# ---------------------------------------------------------------- Г
Lstem = cut(clip('L', 0, 0, 180, 760), rect(160, 0, 400, 190))
Etop = clip('E', 100, 615, 500, 720)
G = unite([Lstem, Etop])

# ---------------------------------------------------------------- Д
DE = unite([PI, bar(60, 480, 110, w=W, seed=41),
            mark([(90, 200), (82, -100)], w=W, seed=43),
            mark([(447, 200), (455, -100)], w=W, seed=47)])

# ---------------------------------------------------------------- Л
LA = unite([Lstem, Etop, diag(70, 660, -30, 120, w=W, seed=51)])

# ---------------------------------------------------------------- нижний регистр
def vstem(x, y0, y1, w=96, seed=0, lean=0.055):
    # y0/y1 — желаемые чернильные границы; круглые концы дают +w/2
    y0, y1 = y0 + w / 2, y1 - w / 2
    dx = (y1 - y0) * lean
    return mark([(x, y0), (x + dx * 0.5, (y0 + y1) / 2), (x + dx, y1)],
                w=w, seed=seed, amp=2)


def topbar(x0, x1, top=505, w=94, seed=0):
    return bar(x0, x1, top - w / 2, w=w, seed=seed, bow=3)


def tail_hook(x, y0=-48, out=115, seed=0):
    return mark([(x, 150), (x + 10, y0), (x + out, y0), ], w=W, seed=seed)


def hook_stem(x, top, y0=-45, out=115, w=94, seed=0):
    """Стойка + хвост одним непрерывным штрихом (Ц/Щ)."""
    y1 = top - w / 2
    yc = y0 + w / 2
    return mark([(x, y1), (x + 6, yc), (x + out, yc)], w=w, seed=seed, amp=1)


# н
nH = unite([vstem(65, 115, 505, seed=101), vstem(280, 115, 505, seed=103),
            bar(80, 265, 305, w=W, seed=105)])

# п
nP = unite([vstem(60, 115, 505, seed=111), vstem(285, 115, 505, seed=113),
            topbar(80, 265, seed=115)])

# г
nG = unite([vstem(55, 115, 505, seed=121), topbar(55, 250, seed=123)])

# т
nT = unite([vstem(175, 115, 505, seed=131), topbar(30, 320, seed=133)])

# д
nD = unite([vstem(55, 115, 505, seed=141), vstem(280, 115, 505, seed=143),
            topbar(75, 260, seed=145), bar(55, 280, 147, w=W, seed=147),
            mark([(55, 170), (52, -80)], w=82, seed=148),
            mark([(280, 170), (283, -80)], w=82, seed=149)])

# л
nL = unite([vstem(300, 115, 505, seed=151), topbar(140, 300, seed=153),
            diag(155, 465, 15, 145, w=W, seed=155)])

# и
nI = unite([vstem(60, 115, 505, seed=161), vstem(285, 115, 505, seed=163),
            diag(80, 135, 300, 485, w=W, seed=165)])

# з — 3 без расширения: масштаб по осям (контур не ломается)
p3 = path_of('three')
b3 = p3.bounds
sx3, sy3 = 0.88, 0.70
nZ = p3.transform(scaleX=sx3, scaleY=sy3,
                  translateX=28 - b3[0] * sx3,
                  translateY=118 - b3[1] * sy3)

# ь: чаша b уменьшена до ~2/3 x-height, стойка остаётся выше
b_small_stem = fit(b_stem, b_stem.bounds[0], b_stem.bounds[2], 106, 505)
b_bowl_small = scale_about(b_bowl, sy=0.86, cy=106)
SOFT = unite([b_small_stem, b_bowl_small])

# ы
YERI = unite([SOFT, vstem(505, 112, 505, seed=171)])

# ц
nTS = unite([vstem(60, 115, 505, seed=111), topbar(80, 265, seed=115),
             hook_stem(285, 505, -45, 110, w=94, seed=181)])

# ч
nCH = unite([vstem(275, 115, 505, seed=191), vstem(60, 360, 505, seed=193),
             bar(60, 275, 360, w=W, seed=195)])

# ш
nSH = unite([vstem(45, 115, 505, seed=201), vstem(175, 115, 505, seed=203),
             vstem(305, 115, 505, seed=205), bar(45, 305, 145, w=W, seed=207)])

# щ
nSHCH = unite([vstem(45, 115, 505, seed=201), vstem(175, 115, 505, seed=203),
               hook_stem(305, 505, -45, 110, w=94, seed=211),
               bar(45, 305, 145, w=W, seed=207)])

# ю
o = path_of('o')
o_shift = move(o, dx=76)
nYU = unite([vstem(50, 115, 505, seed=221), o_shift,
             bar(60, 190, 300, w=W, seed=223)])

# ф
nF = unite([move(o, dx=76), vstem(303, -60, 505, seed=231)])

# ---------------------------------------------------------------- Б, Ь, Ъ, Ы (из b: чистая чаша)
b_stem = cut(b, rect(-300, -300, 122, 900))
b_bowl = cut(b, rect(122, -300, 900, 900))
cap_stem = fit(b_stem, b_stem.bounds[0], b_stem.bounds[2], 106, 690)
BU = unite([cap_stem, b_bowl])
BE = unite([BU, bar(95, 430, 643, w=W, seed=241)])
HT = unite([BU, bar(-120, 120, 643, w=W, seed=243)])
YERI_C = unite([BU, vstem(530, 82, 690, seed=245)])

# ---------------------------------------------------------------- И, Й (прописные)
IC = mirror(path_of('N'), 300)
BRV = mark([(210, 744), (238, 766), (270, 774), (302, 766), (330, 744)], w=74, seed=251, amp=1)
YI = unite([IC, BRV])

# ---------------------------------------------------------------- Ж
def zhe(x, ymid, top, bot, w=96, arm=135):
    parts = [vstem(x, bot, top, w=w, seed=int(x + 7))]
    for sx in (-1, 1):
        parts.append(diag(x, ymid, x + sx * arm, top - w / 2, w=w, seed=int(x + 11 * sx)))
        parts.append(diag(x, ymid, x + sx * arm, bot + w / 2, w=w, seed=int(x + 17 * sx)))
    return unite(parts)


ZH = zhe(280, 400, 700, 100, w=100, arm=230)
# ---------------------------------------------------------------- Ф
PHI = unite([path_of('O'), vstem(254, -80, 700, w=90, seed=261)])
# ---------------------------------------------------------------- Ч
CHE = unite([vstem(420, 100, 700, seed=271), vstem(150, 470, 700, seed=273),
             bar(150, 420, 470, w=W, seed=275)])
# ---------------------------------------------------------------- Ш, Щ
SHA = unite([vstem(60, 100, 700, seed=281), vstem(240, 100, 700, seed=283),
             vstem(420, 100, 700, seed=285), bar(60, 420, 150, w=W, seed=287)])
SHCH = unite([vstem(60, 100, 700, seed=281), vstem(240, 100, 700, seed=283),
              hook_stem(420, 700, -45, 120, w=94, seed=291),
              bar(60, 420, 150, w=W, seed=287)])
# ---------------------------------------------------------------- Э
E3 = unite([mirror(path_of('C'), 200), bar(150, 300, 380, w=W, seed=301)])
# ---------------------------------------------------------------- Ю
O = path_of('O')
YU = unite([vstem(70, 100, 700, seed=311), move(O, dx=145),
            bar(70, 230, 400, w=W, seed=313)])
# ---------------------------------------------------------------- Я
YA = mirror(path_of('R'), 270)
# ---------------------------------------------------------------- Ё
DOT = clip('i', 40, 500, 260, 700)
YIO = unite([path_of('E'), fit(DOT, 150, 232, 748, 820),
             fit(DOT, 292, 374, 748, 820)])

# ---------------------------------------------------------------- строчные: в, ж, э, я, ё, й, ъ
VE = unite([o, vstem(100, 115, 505, seed=321), bar(100, 330, 300, w=W, seed=323)])
ZHE = zhe(185, 310, 505, 115, w=94, arm=155)
EE = unite([mirror(path_of('c'), 186), bar(150, 300, 300, w=W, seed=331)])
OB = cut(o, rect(-500, -500, 2000, 300))
YAA = unite([OB, vstem(320, 115, 505, seed=341),
             bar(190, 320, 300, w=W, seed=343), diag(320, 300, 160, 120, w=W, seed=345)])
YOE = unite([path_of('e'), fit(DOT, 130, 196, 578, 638),
             fit(DOT, 238, 304, 578, 638)])
YII = unite([nI, mark([(190, 550), (218, 572), (250, 580), (282, 572), (310, 550)], w=70, seed=351, amp=1)])
TVERD = unite([SOFT, bar(-90, 120, 470, w=W, seed=361)])

# ---------------------------------------------------------------- З, У (прописные)
# З — форма цифры 3 уже читается как З
copy_glyph('three', 'uni0417', 0x417)
# У = Y + хвост ниже базовой линии
YUP = unite([path_of('Y'), mark([(262, 210), (266, 20), (250, -150)], w=96, seed=371, amp=2)])

# ---------------------------------------------------------------- карта
NEW = {
    0x041F: PI, 0x0426: TSE, 0x0413: G, 0x0414: DE, 0x041B: LA,
    0x043D: nH, 0x0438: nI, 0x0437: nZ, 0x044C: SOFT, 0x044B: YERI,
    0x0442: nT, 0x043B: nL, 0x0434: nD, 0x043F: nP, 0x0433: nG,
    0x0446: nTS, 0x0447: nCH, 0x0448: nSH, 0x0449: nSHCH,
    0x044E: nYU, 0x0444: nF,
    0x0411: BE, 0x042C: BU, 0x042A: HT, 0x042B: YERI_C,
    0x0418: IC, 0x0419: YI, 0x0416: ZH, 0x0424: PHI, 0x0427: CHE,
    0x0428: SHA, 0x0429: SHCH, 0x042D: E3, 0x042E: YU, 0x042F: YA,
    0x0401: YIO,
    0x0432: VE, 0x0436: ZHE, 0x044D: EE, 0x044F: YAA, 0x0451: YOE,
    0x0439: YII, 0x044A: TVERD, 0x0423: YUP,
}
# апроши: 28 слева + 24 справа — в ритме строчных оригинала
for cp, p in NEW.items():
    add('uni%04X' % cp, p, cp, adv=None, lsb=28, rsb=24)

# ---------------------------------------------------------------- name tables
for rec in font['name'].names:
    if rec.nameID in (1, 3, 4, 6, 16):
        try:
            s = rec.toUnicode()
        except Exception:
            continue
        if rec.nameID == 1:
            rec.string = 'International Playboy RU'
        elif rec.nameID == 4:
            rec.string = 'International Playboy RU'
        elif rec.nameID == 6:
            rec.string = 'InternationalPlayboyRU'
        elif rec.nameID == 3:
            rec.string = 'InternationalPlayboyRU;1.0'

# OS/2: диапазон и кодовая страница кириллицы
os2 = font['OS/2']
os2.usFirstCharIndex = 0x20
os2.usLastCharIndex = 0x451
os2.ulUnicodeRange1 |= 1 << 2          # Cyrillic
os2.ulCodePageRange1 |= 1 << 2         # CP1251

font.save(OUT)
print('saved', OUT, 'glyphs', len(font.getGlyphOrder()), 'new', len(CREATED))
