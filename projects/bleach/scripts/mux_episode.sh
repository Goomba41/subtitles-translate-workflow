#!/usr/bin/env bash
set -euo pipefail

if [ "$#" -ne 4 ]; then
  echo "usage: $0 original.mkv rus_18.ass rus_all.ass output.mkv" >&2
  exit 2
fi

orig="$1"
rus18="$2"
rusall="$3"
out="$4"

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
fonts="$(cd "$here/.." && pwd)/fonts"

MKVMERGE="${MKVMERGE:-mkvmerge}"
if ! command -v "$MKVMERGE" >/dev/null 2>&1; then
  echo "mkvmerge не найден. Установите MKVToolNix или задайте MKVMERGE=/path/to/mkvmerge." >&2
  exit 1
fi

args=()
for f in \
  PTSans-Bold.ttf \
  Neucha.ttf \
  PaperJohnnyEinsRU.ttf \
  Pacifico-Regular.ttf \
  MarckScript-Regular.ttf \
  YesevaOne-Regular.ttf \
  ArnovaITCRU.ttf \
  Caveat.ttf
do
  [ -f "$fonts/$f" ] && args+=(--attach-file "$fonts/$f")
done

# 3 — индекс английской полной дорожки в исходном релизе (0-based).
"$MKVMERGE" -o "$out" \
  --default-track-flag 3:no "$orig" \
  --language 0:rus --track-name "0:Russian [18+]" --default-track-flag 0:yes "$rus18" \
  --language 0:rus --track-name "0:Russian [All ages]" --default-track-flag 0:no "$rusall" \
  "${args[@]}"

echo "Готово: $out"
