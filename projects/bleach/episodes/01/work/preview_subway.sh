#!/usr/bin/env bash
# Build projects/bleach/materials/fonts/subway-preview.png
# Local only: no git add / no push.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../../../../.." && pwd)"
cd "$ROOT"

FONT_EN="projects/bleach/materials/fonts/SubwayNovellaDEMO.ttf"
FONT_RU="projects/bleach/materials/fonts/SubwayNovellaRU.ttf"
OUT="projects/bleach/materials/fonts/subway-preview.png"

source /tmp/opencode/cb/.venv/bin/activate

python - "$FONT_EN" "$FONT_RU" "$OUT" <<'PY'
import sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import numpy as np

font_en, font_ru, out = sys.argv[1:4]
W, H = 1800, 1550
BG = (245, 243, 238)
INK = (15, 15, 20)
GREY = (115, 112, 105)
FAINT = (175, 171, 162)

img = Image.new('RGB', (W, H), BG)
d = ImageDraw.Draw(img)

def load(path, size):
    return ImageFont.truetype(path, size)

def label(x, y, text, size=22, fill=GREY):
    d.text((x, y), text, font=load(LIB, size), fill=fill)

LIB = '/usr/share/fonts/liberation/LiberationSans-Regular.ttf'
LIBB = '/usr/share/fonts/liberation/LiberationSans-Bold.ttf'
if not __import__('os').path.exists(LIBB):
    LIBB = LIB

# ------------------------------------------------------------------ header
d.text((40, 28), 'ПРЕВЬЮ: Subway Novella RU', font=load(LIBB, 30), fill=INK)
d.text((40, 68), 'итерация 4: б/ь/ъ/ы — компактная чаша; Ч/ч глубже; М/м = M + V; Л/л дуга; к короткая',
       font=load(LIB, 20), fill=GREY)

# ------------------------------------------------------- original / new rows
label(40, 128, 'ОРИГИНАЛ · Subway Novella (DEMO)', 20)
f_en = load(font_en, 150)
d.text((40, 158), 'SOUL REAPER', font=f_en, fill=INK)

label(40, 355, 'НОВЫЙ · Subway Novella RU', 20)
f_ru = load(font_ru, 150)
d.text((40, 385), 'СИНИГАМИ', font=f_ru, fill=INK)

# component map
label(40, 590, 'Карта заголовка:  С = C   ·   И = зеркальная N   ·   Н = H   ·   Г = перевёрнутая L   ·   А = A   ·   М = M + V', 20)
label(40, 622, 'Итерация 4: б/ь/ъ/ы — чаша в нижних ~2/3; Ч/ч — глубже нижний счётчик; М/м — M + V (жёстче); Л/л — дуга; к — короткая стойка.', 20)

# ------------------------------------------------------------------ alphabet
d.line((40, 668, W - 40, 668), fill=(220, 216, 207), width=2)
label(40, 686, 'ПОЛНЫЙ НАБОР · А–Я, а–я, Ё/ё', 20)
def tracked(x, y, text, size, tracking=2):
    f = load(font_ru, size)
    cx = x
    for ch in text:
        d.text((cx, y), ch, font=f, fill=INK)
        cx += f.getlength(ch) + tracking
tracked(40, 714, ' '.join('АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ'), 52, 0)
tracked(40, 780, ' '.join('абвгдеёжзийклмнопрстуфхцчшщъыьэюя'), 52, 0)
label(40, 844, 'Это дисплейный шрифт: на 28–32 px рваная текстура съедает счётчики; заголовок рассчитан на крупный кегль.', 19)

# ------------------------------------------------------------------ frame mock
# ASS colour &H0A0C6E& is BGR in libass: #6E0C0A.  The same digits read as
# RGB would be #0A0C6E.  Show both so the difference is explicit.
def panel(x, y, w, h, colour, caption):
    # dark, slightly uneven background
    yy = np.linspace(0, 1, h)[:, None]
    base = np.array([26, 28, 34]) * (1 - yy) + np.array([9, 10, 14]) * yy
    arr = np.broadcast_to(base[:, None, :], (h, w, 3)).copy()
    # vignette
    xx = np.linspace(-1, 1, w)[None, :]
    yy2 = np.linspace(-1, 1, h)[:, None]
    vig = np.clip(1.0 - 0.55 * (xx ** 2 + yy2 ** 2), 0.35, 1.0)
    arr = arr * vig[:, :, None]
    # deterministic grain
    rng = np.random.default_rng(7 + x)
    arr = np.clip(arr + rng.normal(0, 3.2, (h, w, 1)), 0, 255)
    p = Image.fromarray(arr.astype('uint8'), 'RGB')
    img.paste(p, (x, y))
    d.rectangle((x, y, x + w - 1, y + h - 1), outline=(58, 54, 52), width=1)

    # title
    txt = 'СИНИГАМИ'
    tf = load(font_ru, 132)
    tmp = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    td = ImageDraw.Draw(tmp)
    box = td.textbbox((0, 0), txt, font=tf)
    tw, th = box[2] - box[0], box[3] - box[1]
    tx, ty = (w - tw) // 2 - box[0], (h - th) // 2 - box[1]
    td.text((tx, ty), txt, font=tf, fill=colour + (255,))
    # glow
    glow = tmp.filter(ImageFilter.GaussianBlur(16))
    p_rgba = p.convert('RGBA')
    p_rgba.alpha_composite(glow)
    # final ASS state: blur 1
    soft = tmp.filter(ImageFilter.GaussianBlur(1.1))
    p_rgba.alpha_composite(soft)
    img.paste(p_rgba.convert('RGB'), (x, y))

    d.text((x, y + h + 12), caption, font=load(LIB, 19), fill=(92, 88, 82))
    d.text((x, y + h + 38), '&H0A0C6E& · blur 1 · fscx/fscy 350 (финальный кадр)', font=load(LIB, 17), fill=(140, 136, 128))

panel(40, 900, 850, 470, (110, 12, 10), 'как реально рендерит libass: BGR → #6E0C0A (тёмно-красный)')
panel(910, 900, 850, 470, (10, 12, 110), 'если читать те же цифры как RGB → #0A0C6E (синий)')

# ------------------------------------------------------------------ footer
d.line((40, 1470, W - 40, 1470), fill=(220, 216, 207), width=2)
d.text((40, 1483), 'Файлы: fonts/SubwayNovellaRU.ttf · episodes/01/work/make_subway.py · episodes/01/work/preview_subway.sh',
       font=load(LIB, 17), fill=(140, 136, 128))
d.text((W - 610, 1483), 'DEMO-исходник: fsType=2, только локально, не распространять',
       font=load(LIB, 17), fill=(140, 136, 128))

img.save(out)
print(out)
PY
