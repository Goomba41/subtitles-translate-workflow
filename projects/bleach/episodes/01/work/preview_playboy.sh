#!/usr/bin/env bash
# Build projects/bleach/materials/fonts/playboy-preview.png
# Local only: no git add / no push.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../../../../.." && pwd)"
cd "$ROOT"

FONT_EN="projects/bleach/materials/fonts/playboy_edit.ttf"
FONT_RU="projects/bleach/materials/fonts/PlayboyRU.ttf"
OUT="projects/bleach/materials/fonts/playboy-preview.png"

source /tmp/opencode/cb/.venv/bin/activate

python - "$FONT_EN" "$FONT_RU" "$OUT" <<'PY'
import sys
from PIL import Image, ImageDraw, ImageFont
import numpy as np

font_en, font_ru, out = sys.argv[1:4]
W, H = 1800, 1560
BG = (245, 243, 238)
INK = (16, 16, 20)
GREY = (112, 109, 102)
FAINT = (172, 168, 158)

img = Image.new('RGB', (W, H), BG)
d = ImageDraw.Draw(img)

LIB = '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf'
LIBB = '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'

def load(path, size):
    return ImageFont.truetype(path, size)

def label(x, y, text, size=20, fill=GREY, bold=False):
    d.text((x, y), text, font=load(LIBB if bold else LIB, size), fill=fill)

def tracked(x, y, text, font, fill=INK, tracking=1):
    cx = x
    for ch in text:
        d.text((cx, y), ch, font=font, fill=fill)
        cx += font.getlength(ch) + tracking

# ------------------------------------------------------------------ header
d.text((40, 26), 'ПРЕВЬЮ: International Playboy RU', font=load(LIBB, 32), fill=INK)
label(40, 68, 'кириллица перерисована из элементов оригинала · латиница скопирована 1:1 · локальная сборка, не для распространения', 20)

# ------------------------------------------------------------------ latin
label(40, 112, 'ОРИГИНАЛ · International Playboy · латиница не изменялась', 20, bold=True)
f_en = load(font_en, 92)
tracked(40, 142, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', f_en, tracking=0)
tracked(40, 242, 'abcdefghijklmnopqrstuvwxyz', load(font_en, 92), tracking=0)

# ------------------------------------------------------------------ cyrillic
label(40, 352, 'НОВЫЙ · International Playboy RU · А–Я, а–я, Ё/ё', 20, bold=True)
f_ru = load(font_ru, 92)
tracked(40, 382, 'АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ', f_ru, tracking=1)
tracked(40, 482, 'абвгдеёжзийклмнопрстуфхцчшщъыьэюя', load(font_ru, 92), tracking=1)

# ------------------------------------------------------------------ signs
d.line((40, 610, W - 40, 610), fill=(219, 215, 206), width=2)
label(40, 628, 'ВЫВЕСКИ · один кегль: оригинал слева, перевод справа', 20, bold=True)

f_en_s = load(font_en, 78)
f_ru_s = load(font_ru, 78)
label(40, 668, 'International Playboy — оригинал', 19, FAINT)
d.text((40, 694), 'Wholes (Good Spirits)', font=f_en_s, fill=INK)
d.text((40, 796), 'Hollows (Bad Spirits)', font=f_en_s, fill=INK)

label(920, 668, 'International Playboy RU — новый', 19, FAINT)
d.text((920, 694), 'Целые (добрые духи)', font=f_ru_s, fill=INK)
d.text((920, 796), 'Пустые (злые духи)', font=f_ru_s, fill=INK)

# ------------------------------------------------------------------ 32 px
label(40, 916, 'РЕАЛЬНЫЙ КЕГЛЬ · 32 px, как в ASS (style Main, fs32)', 20, bold=True)
f32_en = load(font_en, 32)
f32_ru = load(font_ru, 32)
d.text((40, 946), 'Wholes (Good Spirits)      Hollows (Bad Spirits)', font=f32_en, fill=INK)
d.text((40, 986), 'Целые (добрые духи)        Пустые (злые духи)', font=f32_ru, fill=INK)

# ------------------------------------------------------------------ on-frame panel
def panel(x, y, w, h):
    yy = np.linspace(0, 1, h)[:, None]
    base = np.array([27, 29, 34]) * (1 - yy) + np.array([8, 9, 13]) * yy
    arr = np.broadcast_to(base[:, None, :], (h, w, 3)).copy()
    xx = np.linspace(-1, 1, w)[None, :]
    yy2 = np.linspace(-1, 1, h)[:, None]
    vig = np.clip(1.0 - 0.5 * (xx ** 2 + yy2 ** 2), 0.4, 1.0)
    arr = arr * vig[:, :, None]
    rng = np.random.default_rng(11 + x)
    arr = np.clip(arr + rng.normal(0, 3.0, (h, w, 1)), 0, 255)
    img.paste(Image.fromarray(arr.astype('uint8'), 'RGB'), (x, y))
    d.rectangle((x, y, x + w - 1, y + h - 1), outline=(58, 54, 52), width=1)

panel(40, 1040, 1720, 400)
label(64, 1058, 'НА ТЁМНОМ ФОНЕ · вывеска в кадре · цвет как в ASS: #FCF6FA + #364042', 19, (150, 148, 142))
pf1 = load(font_ru, 66)
pf2 = load(font_ru, 40)
d.text((90, 1108), 'Целые', font=pf1, fill=(252, 246, 250))
d.text((90, 1184), '(добрые духи)', font=pf2, fill=(150, 156, 160))
d.text((470, 1108), 'Пустые', font=pf1, fill=(252, 246, 250))
d.text((470, 1184), '(злые духи)', font=pf2, fill=(150, 156, 160))
d.text((900, 1108), 'Wholes', font=pf1, fill=(252, 246, 250))
d.text((900, 1184), '(Good Spirits)', font=pf2, fill=(150, 156, 160))
d.text((1300, 1108), 'Hollows', font=pf1, fill=(252, 246, 250))
d.text((1300, 1184), '(Bad Spirits)', font=pf2, fill=(150, 156, 160))

# ------------------------------------------------------------------ footer
d.line((40, 1476, W - 40, 1476), fill=(219, 215, 206), width=2)
d.text((40, 1492), 'Файлы: fonts/PlayboyRU.ttf · episodes/01/work/make_playboy.py · episodes/01/work/preview_playboy.sh',
       font=load(LIB, 18), fill=(140, 136, 128))
d.text((40, 1520), 'Источник: fonts/playboy_edit.ttf · производный шрифт только локально; коммерческий исходник, не распространять',
       font=load(LIB, 18), fill=(140, 136, 128))

img.save(out)
print(out)
PY
