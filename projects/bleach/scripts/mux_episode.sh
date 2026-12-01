#!/usr/bin/env bash
set -euo pipefail

if [ "$#" -lt 4 ] || [ "$#" -gt 5 ]; then
  echo "usage: $0 original.mkv rus_18.ass rus_all.ass output.mkv [cover.png]" >&2
  exit 2
fi

orig="$1"
rus18="$2"
rusall="$3"
out="$4"
project="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cover="${5:-}"
rus18_label="${RUS18_LABEL:-Russian [18+]}"

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
fonts="$project/materials/fonts"

MKVMERGE="${MKVMERGE:-mkvmerge}"
if ! command -v "$MKVMERGE" >/dev/null 2>&1; then
  echo "mkvmerge не найден. Установите MKVToolNix или задайте MKVMERGE=/path/to/mkvmerge." >&2
  exit 1
fi

args=()
for pair in \
  "PT Sans:PTSans-Bold.ttf" \
  "Shantell Sans:ShantellSans-Bold.ttf" \
  "Shantell Sans Light:ShantellSans-Light.ttf" \
  "Paper Johnny Eins RU:PaperJohnnyEinsRU.ttf" \
  "Subway Novella RU:SubwayNovellaRU.ttf" \
  "Arnova ITC RU:ArnovaITCRU.ttf" \
  "Caveat:Caveat.ttf"
do
  name="${pair%%:*}"
  file="${pair#*:}"
  if [ -f "$fonts/$file" ] && grep -qF "$name" "$rus18" "$rusall"; then
    args+=(--attach-file "$fonts/$file")
  fi
done

cover_args=()
if [ -n "$cover" ]; then
  if [ ! -f "$cover" ]; then
    echo "Обложка не найдена: $cover" >&2
    exit 1
  fi
  cover_args=(--attachment-name cover.png --attach-file "$cover")
fi

# 3 — индекс английской полной дорожки, 4 — английские Signs and Songs.
# В русской сборке Signs не forced: знаки и песни уже есть в русской дорожке.
# --no-attachments: не тащить оригинальные шрифты/обложку из источника;
# в mkv попадают только используемые шрифты + cover.png.
"$MKVMERGE" -o "$out" \
  --no-attachments --default-track-flag 3:no --forced-display-flag 4:no "$orig" \
  --language 0:rus --track-name "0:$rus18_label" --default-track-flag 0:yes "$rus18" \
  --language 0:rus --track-name "0:Russian [All ages]" --default-track-flag 0:no "$rusall" \
  "${args[@]}" "${cover_args[@]}"

echo "Готово: $out"
