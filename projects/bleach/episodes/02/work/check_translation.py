#!/usr/bin/env python3
"""Проверка полноты и формата translation.tsv для эп. 02."""
import csv
import re
import sys
from pathlib import Path

work = Path(__file__).resolve().parent
path = work.parent / "translation.tsv"
rows = list(csv.DictReader(path.open(encoding="utf-8"), delimiter="\t"))

errors = []
warnings = []

ids = [int(r["id"]) for r in rows]
if ids != list(range(1, 530)):
    errors.append(f"id не 1..529: {len(ids)} строк")

need_ru = {
    "Main", "Thoughts", "Flashbacks", "Secondary", "Note", "Poem",
    "Bleach OP 01 - English", "Bleach ED 01 - English",
}
for r in rows:
    i = int(r["id"])
    style = r["style"]
    ru = r.get("ru", "").strip()
    if style in need_ru and not ru:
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
if errors:
    print("ERRORS:")
    for e in errors[:80]:
        print(" ", e)
if warnings:
    print("WARNINGS:")
    for w in warnings[:80]:
        print(" ", w)
sys.exit(1 if errors else 0)
