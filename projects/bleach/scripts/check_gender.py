#!/usr/bin/env python3
"""Эвристическая проверка согласования по полу.

Не заменяет редактора: показывает строки, где формы 1-го/2-го лица
не совпадают с полом говорящего/адресата из dialogue-list.tsv.
"""
import argparse
import csv
import re
import sys
from pathlib import Path

PAIRS = [
    ("пришёл", "пришла"), ("сказал", "сказала"), ("видел", "видела"),
    ("мог", "могла"), ("хотел", "хотела"), ("был", "была"),
    ("должен", "должна"), ("сам", "сама"), ("готов", "готова"),
    ("виноват", "виновата"), ("один", "одна"), ("такой", "такая"),
    ("понял", "поняла"), ("услышал", "услышала"), ("решил", "решила"),
    ("успел", "успела"), ("смотрел", "смотрела"), ("знал", "знала"),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--translation", required=True)
    ap.add_argument("--dialogue-list", required=True)
    ap.add_argument("--strict", action="store_true",
                    help="вернуть код 1 при находках")
    args = ap.parse_args()

    tr = {r["id"]: r for r in csv.DictReader(
        Path(args.translation).open(encoding="utf-8"), delimiter="\t")}
    dl = {r["id"]: r for r in csv.DictReader(
        Path(args.dialogue_list).open(encoding="utf-8"), delimiter="\t")}

    issues = []
    for i, d in dl.items():
        r = tr.get(i)
        if not r or not r.get("ru"):
            continue
        ru = r["ru"].lower()
        sg = d.get("speaker_gender", "")
        ag = d.get("addressee_gender", "")
        for m, f in PAIRS:
            if re.search(r"\bя\b[^.!?]{0,30}\b" + m + r"\b", ru) and sg == "ж":
                issues.append(f"id {i}: 1-е лицо, ж, но «{m}»")
            if re.search(r"\bя\b[^.!?]{0,30}\b" + f + r"\b", ru) and sg == "м":
                issues.append(f"id {i}: 1-е лицо, м, но «{f}»")
            if re.search(r"\bты\b[^.!?]{0,30}\b" + m + r"\b", ru) and ag == "ж":
                issues.append(f"id {i}: 2-е лицо, ж, но «{m}»")
            if re.search(r"\bты\b[^.!?]{0,30}\b" + f + r"\b", ru) and ag == "м":
                issues.append(f"id {i}: 2-е лицо, м, но «{f}»")

    print(f"checked={len(dl)} issues={len(issues)}")
    for x in issues[:100]:
        print("WARN", x)
    if args.strict and issues:
        sys.exit(1)
    print("note: это эвристика; цитаты/молитвы могут не совпадать по полу")


if __name__ == "__main__":
    main()
