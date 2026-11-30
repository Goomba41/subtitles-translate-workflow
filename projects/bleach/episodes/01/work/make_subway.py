#!/usr/bin/env python3
"""Build Subway Novella RU: Latin 1:1 + Cyrillic from the original contours.

The source is a distressed slab display face.  Its glyphs are made of one
self-intersecting main outline plus dozens of small "ink speck" contours.
We never redraw the texture: every Cyrillic letter is assembled from whole
source glyphs (mirrored / flipped / clipped), or from genuinely borrowed
parts (stem = I, bar = foot of L, etc.).

Run:
    source /tmp/opencode/cb/.venv/bin/activate
    python make_subway.py
"""
from __future__ import annotations

import os
import sys

import pathops
from fontTools.ttLib import TTFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.basePen import BasePen

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.normpath(os.path.join(HERE, '../../../materials/fonts/SubwayNovellaDEMO.ttf'))
OUT = os.path.normpath(os.path.join(HERE, '../../../materials/fonts/SubwayNovellaRU.ttf'))

CAP = 735
XH = 505

font = TTFont(SRC)
glyf = font['glyf']
hmtx = font['hmtx']


# --------------------------------------------------------------------------
# low level helpers
# --------------------------------------------------------------------------
def _add_to_cmap(cp: int, name: str):
    for t in font['cmap'].tables:
        if t.format == 4:
            t.cmap[cp] = name


def _store(name: str, glyph, cp: int | None, adv: int, lsb: int | None = None):
    glyph.recalcBounds(glyf)
    glyf[name] = glyph
    # In TrueType the left side bearing in hmtx must equal xMin.
    hmtx[name] = (adv, int(glyph.xMin))
    if cp is not None:
        _add_to_cmap(cp, name)
    return glyph


def xform(src: str, sx: float = 1.0, sy: float = 1.0,
          dx: float = 0.0, dy: float = 0.0) -> object:
    """Return a new glyph from src, with mirror-safe contour winding."""
    pen = TTGlyphPen(glyf)
    det = sx * sy
    tp = TransformPen(pen, (sx, 0, 0, sy, dx, dy))
    if det < 0:
        tp = ReverseContourPen(tp)
    glyf[src].draw(tp, glyf)
    g = pen.glyph()
    g.recalcBounds(glyf)
    return g


def build(parts, adv: int):
    """Concatenate whole glyphs transformed by a 4- or 6-number transform."""
    pen = TTGlyphPen(glyf)
    for part in parts:
        if len(part) == 2:
            src, m = part
        else:
            src, sx, sy, dx, dy = part
            m = (sx, 0, 0, sy, dx, dy)
        g = glyf[src] if isinstance(src, str) else src
        det = m[0] * m[3] - m[1] * m[2]
        tp = TransformPen(pen, m)
        if det < 0:
            tp = ReverseContourPen(tp)
        g.draw(tp, glyf)
    g = pen.glyph()
    g.recalcBounds(glyf)
    return g


def compose(parts, adv: int, name: str, cp: int | None = None,
            lsb: int | None = None):
    """Build and store a composite glyph.

    Concatenation (instead of boolean union) is intentional: contours of the
    original already overlap each other, and non-zero winding keeps the
    result exactly like the source fills.  It also preserves every speck.
    A part is either a glyph name or an already-built glyph object.
    """
    return _store(name, build(parts, adv), cp, adv, lsb)


def mirror_x(src: str, adv: int | None = None) -> object:
    w = adv if adv is not None else hmtx[src][0]
    return xform(src, -1, 1, w, 0)


def flip_y(src: str, top: float = CAP) -> object:
    """Mirror vertically about the cap line; the source bottom maps to `top`."""
    return xform(src, 1, -1, 0, top)


class BendPen(BasePen):
    """Non-linear bend: x' = x + shear*y + bend*(y/CAP)^2."""

    def __init__(self, out, shear=0.0, bend=0.0, cap=CAP):
        super().__init__(None)
        self.out, self.shear, self.bend, self.cap = out, shear, bend, cap

    def _p(self, p):
        x, y = p
        return (x + self.shear * y + self.bend * (y / self.cap) ** 2, y)

    def _moveTo(self, p):
        self.out.moveTo(self._p(p))

    def _lineTo(self, p):
        self.out.lineTo(self._p(p))

    def _qCurveToOne(self, p1, p2):
        self.out.qCurveTo(self._p(p1), self._p(p2))

    def _curveToOne(self, p1, p2, p3):
        self.out.curveTo(self._p(p1), self._p(p2), self._p(p3))

    def _closePath(self):
        self.out.closePath()

    def _endPath(self):
        self.out.endPath()


def bent(src: str, shear: float = 0.0, bend: float = 0.0, cap: float = CAP):
    pen = TTGlyphPen(glyf)
    glyf[src].draw(BendPen(pen, shear, bend, cap), glyf)
    g = pen.glyph()
    g.recalcBounds(glyf)
    return g


def rect_path(x0, y0, x1, y1):
    p = pathops.Path()
    p.moveTo(x0, y0)
    p.lineTo(x1, y0)
    p.lineTo(x1, y1)
    p.lineTo(x0, y1)
    p.close()
    return p


def clip(src: str, box, keep: str = 'inside'):
    """Boolean cut of src by box -> new glyph (texture preserved)."""
    p = pathops.Path()
    glyf[src].draw(p.getPen(), glyf)
    r = rect_path(*box)
    out = pathops.Path()
    if keep == 'inside':
        pathops.intersection([p], [r], out.getPen())
    else:
        pathops.difference([p], [r], out.getPen())
    pen = TTGlyphPen(glyf)
    out.draw(pen)
    g = pen.glyph()
    g.recalcBounds(glyf)
    return g


def add_piece(name: str, glyph, cp: int | None, adv: int, lsb: int | None = None):
    return _store(name, glyph, cp, adv, lsb)


# --------------------------------------------------------------------------
# 1. direct copies: map the Cyrillic code point onto the identical Latin glyph
# --------------------------------------------------------------------------
DIRECT = {
    0x410: 'A', 0x412: 'B', 0x415: 'E', 0x41A: 'K',
    0x41D: 'H', 0x41E: 'O', 0x420: 'P', 0x421: 'C', 0x422: 'T',
    0x425: 'X',
    0x430: 'a', 0x435: 'e', 0x43E: 'o', 0x440: 'p', 0x441: 'c',
    0x445: 'x', 0x443: 'y',
}
for cp, name in DIRECT.items():
    _add_to_cmap(cp, name)


# --------------------------------------------------------------------------
# 2. title letters: С И Н Г А М
# --------------------------------------------------------------------------
# И: N mirrored around its own advance width.  N's diagonal goes bottom-left
# -> top-right; the mirror gives bottom-right -> top-left, i.e. Cyrillic И.
_store('uni0418', mirror_x('N'), 0x418, hmtx['N'][0], hmtx['N'][1])

# Г: L turned upside down about the cap line.  L's foot becomes the top arm;
# L's cap serif becomes the bottom serif.  No new drawing at all.
_store('uni0413', flip_y('L'), 0x413, 580, hmtx['L'][1])

# М: the original M with a straight V laid into its counter.  The stems and
# serifs stay original; the V hardens the diagonals and the middle joint
# without turning the letter into "V + two stems".
compose([('M', 1, 1, 0, 0), ('V', 1.0, 0.97, 0, 0)],
        820, 'uni041C', 0x41C)



# --------------------------------------------------------------------------
# 3. borrowed components
# --------------------------------------------------------------------------
# The face is built from overlapping contours, so a "part" can be cut out of
# a source letter with a boolean box and then placed exactly as it is.
Lbar = clip('L', (-50, -50, 700, 135))       # L's foot: a serifed bar
Istem = clip('i', (-50, -50, 400, 520))      # x-height stem with both serifs
Dbowl = xform('D', 0.93, 0.685, 0, 0)       # one B-like bowl, rounded top at x-height
Oarc = clip('O', (-50, 640, 700, 800))       # cap arc for Й / й
Qdesc = clip('q', (320, -260, 560, 30))      # q's descender with its foot
Tbar = clip('T', (-50, 580, 700, 800))       # top bar with downward terminals


# --------------------------------------------------------------------------
# 4. remaining uppercase
# --------------------------------------------------------------------------
# Б: D's bowl (B-like counter) + full stem + a bar running right at cap.
compose([(Dbowl, 1, 1, 0, 0), ('I', 1, 1, 0, 0),
         (Lbar, 1.08, 1, 0, 600)],
        640, 'uni0411', 0x411)
# Д / Л are built after the basic forms (they need the diagonal stems).
# Ё: E + two real ink dots (period scaled down).
compose([('E', 1, 1, 0, 0),
         ('period', 0.52, 0.52, 140, 750),
         ('period', 0.52, 0.52, 350, 750)],
        587, 'uni0401', 0x401)
# Ж: X + a central stem.  X already has exactly four arms.
compose([('X', 1, 1, 10, 0), ('I', 0.85, 1.0, 200, 0)],
        700, 'uni0416', 0x416)
# З: the digit three is the same skeleton; just give it Cyrillic bearings.
compose([('three', 1, 1, 50, 0)], 520, 'uni0417', 0x417)
# Й: И + a thin cap-arc as breve.
compose([('uni0418', 1, 1, 0, 0), (Oarc, 0.90, 0.80, 50, 248)],
        687, 'uni0419', 0x419)
# П: two I stems + L's foot as the top bar.
compose([('I', 1, 1, 0, 0), ('I', 1, 1, 420, 0), (Lbar, 1.30, 1.0, 0, 600)],
        790, 'uni041F', 0x41F)
# Л: П with a gently curved left leg (not a straight wedge).
Lleg = bent('I', shear=0.18, bend=-45)
compose([(Lleg, 1, 1, 0, 0), ('I', 1, 1, 470, 0),
         (Lbar, 1.45, 1.0, 0, 600)],
        835, 'uni041B', 0x41B)
# Д: sheared left leg + right stem + top and bottom bars.
compose([('I', (1, 0, 0.15, 1, 60, 0)), ('I', 1, 1, 540, 0),
         (Lbar, 1.50, 1.0, 60, 600),
         (Lbar, 1.75, 1.0, 10, -40)],
        1020, 'uni0414', 0x414)
# У: lowercase y gives the right skeleton (arms meet on the baseline, tail
# below).  The arms are scaled to cap height, the descender less, so the tail
# stays expressive without crashing into the next line.
Yup = clip('y', (-50, 0, 600, 600))
Ylow = clip('y', (-50, -300, 600, 60))
compose([(Yup, 1.30, 1.45, 0, 30), (Ylow, 1.30, 0.90, 0, 0)],
        680, 'uni0423', 0x423)
# Ф: O + a stem that overshoots both sides.
compose([('O', 1, 1, 50, 0), ('I', 0.95, 1.216, 220, -78)],
        760, 'uni0424', 0x424)
# Ц: П + bottom bar + q's descender on the right.
compose([('uni041F', 1, 1, 0, 0), (Lbar, 1.35, 1.0, 0, 0),
         (Qdesc, 1.0, 1.0, 230, 60)],
        800, 'uni0426', 0x426)
# Ч: left stem is the TOP half (cap -> bar), right stem is full height.
# This is the orientation of PT Sans / any Cyrillic Ч: bottom-left is open.
ChTop = clip('I', (-50, 260, 400, 800))
compose([(ChTop, 1, 1, 0, 0), ('I', 1, 1, 380, 0),
         (Lbar, 1.0, 1.0, 0, 260)],
        740, 'uni0427', 0x427)
# Ш: three stems + bottom bar.
compose([('I', 1, 1, 0, 0), ('I', 1, 1, 390, 0), ('I', 1, 1, 780, 0),
         (Lbar, 1.98, 1.0, -5, 0)],
        1180, 'uni0428', 0x428)
# Щ: Ш + descender.
compose([('uni0428', 1, 1, 0, 0), (Qdesc, 1.0, 1.0, 590, 60)],
        1180, 'uni0429', 0x429)
# Ъ: same B-like bowl + a bar running left from the stem top.
compose([(Dbowl, 1, 1, 80, 0), ('I', 1, 1, 80, 0),
         (Lbar, -0.55, 1, 280, 600)],
        800, 'uni042A', 0x42A)
# Ы: B-like bowl + a separate right stem with a real gap.
compose([(Dbowl, 1, 1, 0, 0), ('I', 1, 1, 0, 0),
         ('I', 0.80, 1, 680, 0)],
        1000, 'uni042B', 0x42B)
# Ь: B-like bowl + full stem; no top bar.
compose([(Dbowl, 1, 1, 0, 0), ('I', 1, 1, 0, 0)],
        620, 'uni042C', 0x42C)
# Э: mirrored C + a tongue growing left from the right bowl.
compose([(mirror_x('C'), 1, 1, 0, 0), (Lbar, -0.80, 1.0, 470, 320)],
        590, 'uni042D', 0x42D)
# Ю: stem + O + a short connector.
compose([('I', 1, 1, 0, 0), ('O', 1, 1, 240, 0),
         (Lbar, 0.50, 1.0, 140, 320)],
        920, 'uni042E', 0x42E)
# Я: mirrored R.
add_piece('uni042F', mirror_x('R'), 0x42F, 650)


# --------------------------------------------------------------------------
# 5. lowercase
# --------------------------------------------------------------------------
# ь: b cut at x-height + b's top serif; bowl widened a little for the counter.
B_low = clip('b', (-50, -50, 600, 510))
# The bowl occupies the lower ~2/3 only; the stem stays x-height and visible.
BowlSmall = build([(B_low, 0.85, 0.66, 0, 0)], 0)
U_soft = build([(BowlSmall, 1, 1, 0, 0), (Istem, 1, 1.035, 0, 0)], 520)
add_piece('uni044C', U_soft, 0x44C, 520)

# б: the same compact x-height body as ь, plus the flag at the top.
compose([('uni044C', 1, 1, 0, 0), (Tbar, 0.45, 0.45, 150, 179)],
        520, 'uni0431', 0x431)
# в: B compressed to x-height.
compose([('B', 0.85, 0.688, 0, 0)], 530, 'uni0432', 0x432)
# г: Г compressed.
compose([('uni0413', 0.80, 0.687, 0, 0)], 480, 'uni0433', 0x433)
# д: Д compressed.
compose([('uni0414', 0.70, 0.687, 20, 0)], 740, 'uni0434', 0x434)
# ж: Ж compressed.
compose([('uni0416', 0.85, 0.687, 0, 0)], 630, 'uni0436', 0x436)
# з: the digit three at x-height.
compose([('three', 0.90, 0.695, 20, 0)], 440, 'uni0437', 0x437)
# и: N mirrored and compressed — proper diagonal, not a mirrored n.
compose([(mirror_x('N'), 0.78, 0.687, 0, 0)], 550, 'uni0438', 0x438)
# й: и + breve.
compose([('uni0438', 1, 1, 0, 0), (Oarc, 0.55, 0.55, 89, 168)],
        550, 'uni0439', 0x439)
# л: Л compressed.
compose([('uni041B', 0.80, 0.687, 0, 0)], 670, 'uni043B', 0x43B)
# н: H compressed.
compose([('H', 0.82, 0.685, 0, 0)], 570, 'uni043D', 0x43D)
# п: П compressed.
compose([('uni041F', 0.82, 0.685, 0, 0)], 650, 'uni043F', 0x43F)
# т: T compressed.
compose([('T', 0.85, 0.685, 0, 0)], 510, 'uni0442', 0x442)
# ф: o + stem.
compose([('o', 1, 1, 0, 0), ('I', 0.70, 0.973, 115, -108)],
        500, 'uni0444', 0x444)
# ц: Ц compressed.
compose([('uni0426', 0.68, 0.685, 0, 0)], 560, 'uni0446', 0x446)
# ч: same orientation as Ч, but scaled to x-height.
ChTopLow = clip('i', (-50, 160, 400, 520))
compose([(ChTopLow, 1, 1, 0, 0), (Istem, 1, 1, 380, 0),
         (Lbar, 1.0, 1.0, 0, 160)],
        670, 'uni0447', 0x447)
# к: short x-height stem + the original k arm/leg.
Klow = clip('k', (-50, -50, 600, 520))
Ktop = clip('I', (-50, 455, 400, 520))
compose([(Klow, 1, 1, 0, 0), (Ktop, 0.75, 1, 0, 0)],
        580, 'uni043A', 0x43A)
# м: the hardened M scaled to x-height — straight diagonals, not Latin arches.
compose([('uni041C', 0.80, 0.685, 0, 0)],
        690, 'uni043C', 0x43C)
# ш: Ш compressed.
compose([('uni0428', 0.68, 0.685, 0, 0)], 800, 'uni0448', 0x448)
# щ: Щ compressed.
compose([('uni0429', 0.63, 0.685, 0, 0)], 740, 'uni0449', 0x449)
# ъ: ь + left bar at x-height.
compose([('uni044C', 1, 1, 120, 0), (Lbar, -0.55, 1.0, 310, 370)],
        650, 'uni044A', 0x44A)
# ы: ь + a separate right stem with a real gap.
compose([('uni044C', 1, 1, 0, 0), (Istem, 1, 1.035, 500, 0)],
        780, 'uni044B', 0x44B)
# э: mirrored c + tongue.
compose([(mirror_x('c'), 1, 1, 0, 0), (Lbar, -0.45, 1.0, 420, 190)],
        460, 'uni044D', 0x44D)
# ю: Ю compressed.
compose([('uni042E', 0.70, 0.685, 0, 0)], 650, 'uni044E', 0x44E)
# я: R mirrored and compressed — bowl + leg, not a mirrored r.
compose([(mirror_x('R'), 0.68, 0.687, 0, 0)], 460, 'uni044F', 0x44F)
# ё: e + dots.
compose([('e', 1, 1, 0, 0),
         ('period', 0.32, 0.32, 100, 550),
         ('period', 0.32, 0.32, 260, 550)],
        441, 'uni0451', 0x451)

# --------------------------------------------------------------------------
# 4. finalize
# --------------------------------------------------------------------------
# recompute font-wide bbox from all glyphs
xmin = ymin = 10**9
xmax = ymax = -10**9
for gname in font.getGlyphOrder():
    g = glyf[gname]
    if g.numberOfContours == 0:
        continue
    g.recalcBounds(glyf)
    xmin = min(xmin, g.xMin)
    ymin = min(ymin, g.yMin)
    xmax = max(xmax, g.xMax)
    ymax = max(ymax, g.yMax)
font['head'].xMin = xmin
font['head'].yMin = ymin
font['head'].xMax = xmax
font['head'].yMax = ymax

# Cyrillic Unicode range bit (bit 2 of ulUnicodeRange1)
font['OS/2'].ulUnicodeRange1 |= 1 << 2
font['OS/2'].ulCodePageRange1 |= 1 << 2  # 1251

_cps = [cp for cp in font.getBestCmap() if cp <= 0xFFFF]
font['OS/2'].usFirstCharIndex = min(_cps)
font['OS/2'].usLastCharIndex = max(_cps)
font['hhea'].advanceWidthMax = max(adv for adv, _ in hmtx.metrics.values())

# name table: keep the same face, mark the Cyrillic build
for rec in font['name'].names:
    if rec.nameID == 1:
        rec.string = 'Subway Novella RU'
    elif rec.nameID == 3:
        rec.string = 'KevinChristopher: Subway Novella RU: 2011'
    elif rec.nameID == 4:
        rec.string = 'Subway Novella RU'
    elif rec.nameID == 6:
        rec.string = 'SubwayNovellaRU'
    elif rec.nameID == 16:
        rec.string = 'Subway Novella RU'
    elif rec.nameID == 18:
        rec.string = 'Subway Novella RU'

font['maxp'].numGlyphs = len(font.getGlyphOrder())

# Device-metric tables are stale after appending glyphs; they are optional.
for _tag in ('hdmx', 'LTSH', 'VDMX'):
    if _tag in font:
        del font[_tag]

font.save(OUT)
print('saved', OUT, len(font.getGlyphOrder()), 'glyphs')
