#!/usr/bin/env python3
"""Синхронизирует translation.tsv с входными файлами сборки.

Единый источник для переводчика и редактора — ../translation.tsv.
Скрипт раскладывает его обратно в ru1.tsv / ru2.tsv / ru3.tsv и soft.tsv,
которые читает build_ru.py.
"""
from pathlib import Path

work = Path(__file__).resolve().parent
table = work.parent / "translation.tsv"

ru1, ru2, ru3, soft = [], [], [], []
for line in table.read_text(encoding="utf-8").splitlines():
    p = line.split("\t")
    if not p or p[0] == "id" or not p[0].isdigit():
        continue
    i = int(p[0])
    # id, start, style, en, ru, register, ru_soft, speaker, addressee
    ru = p[4] if len(p) > 4 else ""
    ru_soft = p[6] if len(p) > 6 else ""
    if ru:
        row = f"{i}\t{ru}"
        (ru1 if i <= 110 else ru2 if i <= 220 else ru3).append(row)
    if ru_soft:
        soft.append(f"{i}\t{ru_soft}")

for name, rows in (("ru1.tsv", ru1), ("ru2.tsv", ru2), ("ru3.tsv", ru3), ("soft.tsv", soft)):
    (work / name).write_text("\n".join(rows) + ("\n" if rows else ""), encoding="utf-8")

print(f"ru1={len(ru1)} ru2={len(ru2)} ru3={len(ru3)} soft={len(soft)}")
