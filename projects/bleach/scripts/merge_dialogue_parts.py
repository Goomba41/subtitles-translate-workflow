#!/usr/bin/env python3
"""Склеивает dialogue-list.part*.tsv в один файл, сортируя по времени."""
import argparse
import csv
from pathlib import Path


def sec(t):
    h, m, s = t.split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("parts", nargs="+")
    args = ap.parse_args()

    rows = []
    fields = None
    for part in args.parts:
        with Path(part).open(encoding="utf-8") as f:
            reader = csv.DictReader(f, delimiter="\t")
            if fields is None:
                fields = reader.fieldnames
            for r in reader:
                rows.append(r)

    if not fields:
        raise SystemExit("пустые входные файлы")

    seen = set()
    unique = []
    for r in rows:
        i = r["id"]
        if i in seen:
            raise SystemExit(f"дублирующийся id: {i}")
        seen.add(i)
        unique.append(r)

    unique.sort(key=lambda r: (sec(r["start"]), int(r["id"])))
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, delimiter="\t",
                           lineterminator="\n")
        w.writeheader()
        w.writerows(unique)
    print(f"written {out}: {len(unique)} rows")


if __name__ == "__main__":
    main()
