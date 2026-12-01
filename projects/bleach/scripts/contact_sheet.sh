#!/usr/bin/env bash
set -euo pipefail

if [ "$#" -lt 4 ]; then
  echo "usage: $0 video.mkv out.png sid timestamp [timestamp ...]" >&2
  echo "  sid — номер дорожки для mpv (--sid), можно 'no'" >&2
  exit 2
fi

video="$1"
out="$2"
sid="$3"
shift 3

tmp="$(mktemp -d /tmp/contact-sheet.XXXXXX)"
trap 'rm -rf "$tmp"' EXIT

i=0
for t in "$@"; do
  d="$tmp/$i"
  mkdir -p "$d"
  sid_arg=()
  [ "$sid" != "no" ] && sid_arg=(--sid="$sid")
  mpv --no-config --vo=image --vo-image-outdir="$d" --vo-image-format=png \
    "${sid_arg[@]}" --start="$t" --frames=1 --no-audio --really-quiet \
    "$video" >/dev/null 2>&1
  f="$(find "$d" -type f -name '*.png' | head -1)"
  [ -n "$f" ] || { echo "no frame at $t" >&2; exit 1; }
  magick "$f" -resize 480x -gravity south -background '#000000B0' \
    -splice 0x26 -fill white -pointsize 18 -annotate +0+4 "$t" \
    "$tmp/frame_$(printf '%02d' "$i").png"
  i=$((i + 1))
done

magick montage "$tmp"/frame_*.png -tile 3x -geometry +4+4 -background '#111111' "$out"
echo "written $out"
