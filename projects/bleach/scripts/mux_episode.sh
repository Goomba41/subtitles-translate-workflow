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
cover="${5:-$project/materials/cover.png}"

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
fonts="$project/materials/fonts"

MKVMERGE="${MKVMERGE:-mkvmerge}"
if ! command -v "$MKVMERGE" >/dev/null 2>&1; then
  echo "mkvmerge не найден. Установите MKVToolNix или задайте MKVMERGE=/path/to/mkvmerge." >&2
  exit 1
fi

args=()
for f in \
  PTSans-Bold.ttf \
  ShantellSans-Bold.ttf \
  PaperJohnnyEinsRU.ttf \
  SubwayNovellaRU.ttf \
  ArnovaITCRU.ttf \
  Caveat.ttf
do
  [ -f "$fonts/$f" ] && args+=(--attach-file "$fonts/$f")
done

cover_args=()
if [ -f "$cover" ]; then
  cover_args=(--attach-file "$cover" --attachment-name cover.png)
fi

# 3 — индекс английской полной дорожки в исходном релизе (0-based).
# --no-attachments: не тащить оригинальные шрифты/обложку из источника;
# в mkv попадают только используемые шрифты + cover.png.
"$MKVMERGE" -o "$out" \
  --no-attachments --default-track-flag 3:no "$orig" \
  --language 0:rus --track-name "0:Russian [18+]" --default-track-flag 0:yes "$rus18" \
  --language 0:rus --track-name "0:Russian [All ages]" --default-track-flag 0:no "$rusall" \
  "${args[@]}" "${cover_args[@]}"

echo "Готово: $out"
