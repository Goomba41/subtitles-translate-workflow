#!/usr/bin/env bash
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
dest="$(cd "$here/.." && pwd)/materials/fonts"
mkdir -p "$dest"

base="https://raw.githubusercontent.com/google/fonts/main/ofl"

get() {
  echo "→ $2"
  curl -fL --retry 3 "$1" -o "$dest/$2"
}

get "$base/ptsans/PT_Sans-Web-Bold.ttf" "PTSans-Bold.ttf"
get "$base/caveat/Caveat%5Bwght%5D.ttf" "Caveat.ttf"
get "$base/shantellsans/ShantellSans%5BBNCE,INFM,SPAC,wght%5D.ttf" "ShantellSans-Variable.ttf"

echo
echo "Шрифты в: $dest"
echo "PaperJohnnyEinsRU.ttf собирается локально:"
echo "  episodes/01/work/make_font.py (нужен оригинал Paper Johnny Eins, не входит в репозиторий)"
