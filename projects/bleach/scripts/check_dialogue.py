#!/usr/bin/env python3
"""Проверка структуры dialogue-list.tsv."""
import argparse
import csv
import sys
from pathlib import Path

VALID_GENDER = {"м", "ж", "смеш.", "неизв.", ""}
VALID_SCREEN = {"на экране", "за кадром", ""}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dialogue-list", required=True)
    args = ap.parse_args()

    rows = list(csv.DictReader(
        Path(args.dialogue_list).open(encoding="utf-8"), delimiter="\t"))
    errors = []
    for r in rows:
        i = r["id"]
        if r.get("speaker_gender") not in VALID_GENDER:
            errors.append(f"id {i}: speaker_gender={r.get('speaker_gender')!r}")
        if r.get("addressee_gender") not in VALID_GENDER:
            errors.append(f"id {i}: addressee_gender={r.get('addressee_gender')!r}")
        if r.get("addressee") in {"м", "ж"}:
            errors.append(f"id {i}: addressee={r.get('addressee')!r} (сдвиг колонок?)")
        if r.get("on_screen") not in VALID_SCREEN:
            errors.append(f"id {i}: on_screen={r.get('on_screen')!r}")
        if r.get("register") or r.get("ru"):
            errors.append(f"id {i}: register/ru должны быть пустыми")

    print(f"rows={len(rows)} errors={len(errors)}")
    for e in errors[:100]:
        print(" ", e)
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
