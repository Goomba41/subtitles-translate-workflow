#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"

SRC="../../../materials/fonts/ArnovaITC.ttf"
NEW="../../../materials/fonts/ArnovaITCRU.ttf"
OUT="../../../materials/fonts/arnova-preview.png"
LBL="$(fc-match -f '%{file}' 'Liberation Sans')"

magick -size 1900x1320 xc:'#101010' \
  -fill '#888' -font "$LBL" -pointsize 20 -gravity northwest \
  -annotate +20+12 "Arnova ITC TT — латиница (оригинал)" \
  -fill white -font "$SRC" -pointsize 80 \
  -annotate +20+40  "ABCDEFGHIJKLM" \
  -annotate +20+130 "NOPQRSTUVWXYZ" \
  -annotate +20+220 "abcdefghijklm" \
  -annotate +20+310 "nopqrstuvwxyz" \
  -fill '#888' -font "$LBL" -pointsize 20 \
  -annotate +20+405 "Arnova ITC RU — кириллица (новая)" \
  -fill white -font "$NEW" -pointsize 80 \
  -annotate +20+435 "АБВГДЕЁЖЗИЙКЛМНОП" \
  -annotate +20+525 "РСТУФХЦЧШЩЪЫЬЭЮЯ" \
  -annotate +20+615 "абвгдеёжзийклмноп" \
  -annotate +20+705 "рстуфхцчшщъыьэюя" \
  -fill '#888' -font "$LBL" -pointsize 20 \
  -annotate +20+800 "EN — оригинал, Arnova ITC TT" \
  -fill white -font "$SRC" -pointsize 64 \
  -annotate +20+830 "We have no form, therefore we fear it." \
  -annotate +20+920 "Yet because we are formless, we revere it." \
  -fill '#888' -font "$LBL" -pointsize 20 \
  -annotate +20+1015 "RU — перевод, Arnova ITC RU" \
  -fill white -font "$NEW" -pointsize 64 \
  -annotate +20+1045 "У нас нет формы, поэтому мы боимся её." \
  -annotate +20+1135 "Но поскольку мы бесформенны, мы её чтим." \
  "$OUT"

echo "Готово: $OUT"
