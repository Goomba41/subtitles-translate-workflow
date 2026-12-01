#!/usr/bin/env python3
"""Проверка длины строк перевода с учётом авторазбивки build_ru.

Показывает только строки, которые нельзя уложить в 3 строки при заданной
ширине (или где ручной \\N даёт слишком длинную строку).
"""
import argparse
import csv
import sys
from pathlib import Path

from PIL import ImageFont

INF = 10**9


def width(text, font):
    return font.getlength(text)


def best_max(words, k, font):
    n = len(words)
    dp = [[INF] * (k + 1) for _ in range(n + 1)]
    dp[0][0] = 0
    for j in range(1, k + 1):
        for i in range(1, n + 1):
            for p in range(j - 1, i):
                w = width(" ".join(words[p:i]), font)
                dp[i][j] = min(dp[i][j], max(dp[p][j - 1], w))
    return dp[n][k]


def fits(text, font, max_width, max_lines=3):
    if "\\N" in text:
        parts = [p.strip() for p in text.split("\\N") if p.strip()]
        if len(parts) > max_lines:
            return False, max(width(p, font) for p in parts), len(parts)
        return all(width(p, font) <= max_width for p in parts), \
            max(width(p, font) for p in parts), len(parts)

    words = [w for w in text.split(" ") if w]
    if not words:
        return True, 0, 0
    best = min(best_max(words, k, font) for k in range(1, max_lines + 1))
    return best <= max_width, best, 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--translation", required=True)
    ap.add_argument("--font", default=None)
    ap.add_argument("--size", type=int, default=32)
    ap.add_argument("--max-width", type=int, default=640)
    args = ap.parse_args()

    font_path = args.font or str(
        Path(__file__).resolve().parent.parent / "materials/fonts/PTSans-Bold.ttf")
    font = ImageFont.truetype(font_path, args.size)

    rows = list(csv.DictReader(
        Path(args.translation).open(encoding="utf-8"), delimiter="\t"))
    issues = []
    for r in rows:
        ru = r.get("ru", "")
        if not ru:
            continue
        ok, w, lines = fits(ru, font, args.max_width)
        if not ok:
            issues.append((round(w), r["id"], lines, ru))
    print(f"checked={len(rows)} unformattable={len(issues)} limit={args.max_width}")
    for w, i, lines, text in sorted(issues, reverse=True)[:60]:
        extra = f" ({lines} строк)" if lines else ""
        print(f"  {w:4}px id {i}{extra}: {text}")
    sys.exit(1 if issues else 0)


if __name__ == "__main__":
    main()
