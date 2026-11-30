#!/usr/bin/env bash
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
dest="$(cd "$here/.." && pwd)/fonts"
mkdir -p "$dest"

base="https://raw.githubusercontent.com/google/fonts/main/ofl"

get() {
  echo "→ $2"
  curl -fL --retry 3 "$1" -o "$dest/$2"
}

get "$base/ptsans/PT_Sans-Web-Bold.ttf" "PTSans-Bold.ttf"
get "$base/neucha/Neucha.ttf" "Neucha.ttf"
get "$base/pacifico/Pacifico-Regular.ttf" "Pacifico-Regular.ttf"
get "$base/marckscript/MarckScript-Regular.ttf" "MarckScript-Regular.ttf"
get "$base/yesevaone/YesevaOne-Regular.ttf" "YesevaOne-Regular.ttf"
get "$base/caveat/Caveat%5Bwght%5D.ttf" "Caveat.ttf"

echo
echo "Шрифты в: $dest"
echo "PaperJohnnyEinsRU.ttf собирается локально:"
echo "  episodes/01/work/make_font.py (нужен оригинал Paper Johnny Eins, не входит в репозиторий)"
