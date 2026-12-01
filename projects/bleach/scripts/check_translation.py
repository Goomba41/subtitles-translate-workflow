#!/usr/bin/env python3
"""Проверка полноты translation.tsv (универсальная).

Пример:
  python scripts/check_translation.py \
    --translation episodes/02/translation.tsv
"""
import argparse
import csv
import re
import sys
from pathlib import Path

NEED_RU = {
    "Main", "Thoughts", "Flashbacks", "Secondary", "Note", "Poem",
    "Bleach OP 01 - English", "Bleach ED 01 - English",
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--translation", required=True)
    ap.add_argument("--expected", type=int, default=0,
                    help="ожидаемое число строк (0 — не проверять)")
    args = ap.parse_args()

    rows = list(csv.DictReader(
        Path(args.translation).open(encoding="utf-8"), delimiter="\t"))
    errors, warnings = [], []

    ids = [int(r["id"]) for r in rows]
    if args.expected and len(ids) != args.expected:
        errors.append(f"строк {len(ids)}, ожидалось {args.expected}")
    if len(set(ids)) != len(ids):
        errors.append("повторяющиеся id")

    for r in rows:
        i = int(r["id"])
        style = r["style"]
        ru = r.get("ru", "").strip()
        if style in NEED_RU and not ru:
            errors.append(f"id {i}: пустой ru ({style})")
        if style == "Bleach OP 01 - Romanji" and ru:
            warnings.append(f"id {i}: переведён OP Romanji")
        if style == "Bleach ED 01 - Romanji" and i >= 45 and ru:
            warnings.append(f"id {i}: переведён японский ED Romanji")
        if ru and re.search(r"\{[^}]*\}", ru):
            errors.append(f"id {i}: ASS-тег в ru")
        if style in {"Main", "Thoughts", "Flashbacks", "Secondary"} and not r.get("speaker"):
            warnings.append(f"id {i}: нет speaker")
        if r.get("register") in {"strong", "profane"} and not r.get("ru_soft", "").strip():
            warnings.append(f"id {i}: {r['register']} без ru_soft")

    print(f"rows={len(rows)} filled={sum(1 for r in rows if r.get('ru','').strip())}")
    for e in errors[:80]:
        print("ERROR", e)
    for w in warnings[:80]:
        print("WARN ", w)
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
