#!/usr/bin/env python3
"""Строит skeleton.tsv: id из uniq.tsv + первое событие из full.ass.

Пример:
  python scripts/build_dialogue_skeleton.py \
    --full episodes/02/work/full.ass \
    --uniq episodes/02/work/uniq.tsv \
    --out episodes/02/work/skeleton.tsv
"""
import argparse
import re
from pathlib import Path

TAG = re.compile(r"\{[^}]*\}")


def visible(text: str) -> str:
    return TAG.sub("", text).strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--full", required=True)
    ap.add_argument("--uniq", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    first = {}
    for line in Path(args.full).read_text(encoding="utf-8-sig").splitlines():
        if not line.startswith("Dialogue:"):
            continue
        p = line[9:].split(",", 9)
        if len(p) < 10:
            continue
        style = p[3].strip()
        key = visible(p[9])
        if key and key not in first:
            first[key] = (p[1].strip(), p[2].strip(), style)

    rows = []
    for line in Path(args.uniq).read_text(encoding="utf-8").splitlines():
        p = line.split("\t")
        if len(p) < 5 or not p[0].isdigit():
            continue
        uid, text = int(p[0]), p[4]
        if text not in first:
            continue
        start, end, style = first[text]
        rows.append((uid, start, end, style, text))

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as f:
        f.write("id\tstart\tend\tstyle\ttext\n")
        for r in rows:
            f.write("\t".join(str(x) for x in r) + "\n")
    print(f"written {out}: {len(rows)} unique rows")


if __name__ == "__main__":
    main()
