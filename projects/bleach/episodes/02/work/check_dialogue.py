#!/usr/bin/env python3
"""Проверка структуры dialogue-list.tsv (эп. 02)."""
import csv
import sys
from pathlib import Path

path = Path(__file__).resolve().parent.parent / "dialogue-list.tsv"
rows = list(csv.DictReader(path.open(encoding="utf-8"), delimiter="\t"))
valid_gender = {"м", "ж", "смеш.", "неизв.", ""}
errors = []

for r in rows:
    i = r["id"]
    if r.get("speaker_gender") not in valid_gender:
        errors.append(f"id {i}: speaker_gender={r.get('speaker_gender')!r}")
    if r.get("addressee_gender") not in valid_gender:
        errors.append(f"id {i}: addressee_gender={r.get('addressee_gender')!r}")
    if r.get("addressee") in {"м", "ж"}:
        errors.append(f"id {i}: addressee={r.get('addressee')!r} (похоже на сдвиг колонок)")
    if r.get("on_screen") not in {"на экране", "за кадром", ""}:
        errors.append(f"id {i}: on_screen={r.get('on_screen')!r}")
    if r.get("register") or r.get("ru"):
        errors.append(f"id {i}: register/ru должны быть пустыми")

print(f"rows={len(rows)} errors={len(errors)}")
for e in errors:
    print(" ", e)
sys.exit(1 if errors else 0)
