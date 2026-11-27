#!/usr/bin/env python3
"""Извлекает полную английскую дорожку из mkv и строит src.tsv / uniq.tsv.

Пример:
  python scripts/prepare_source.py \
    --mkv "/path/to/01 - Death and Strawberry.mkv" \
    --work episodes/01/work
"""
import argparse
import json
import re
import subprocess
import sys
from collections import OrderedDict
from pathlib import Path

TAG = re.compile(r"\{[^}]*\}")


def ffprobe_streams(mkv: Path):
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(mkv)],
        text=True,
    )
    return json.loads(out)["streams"]


def find_sub(streams, needle: str):
    subs = [s for s in streams if s.get("codec_type") == "subtitle"]
    for s in subs:
        title = s.get("tags", {}).get("title", "")
        if needle.lower() in title.lower():
            return s
    print("Не найдена дорожка, содержащая:", needle, file=sys.stderr)
    print("Доступные субтитры:", file=sys.stderr)
    for s in subs:
        t = s.get("tags", {})
        print(
            f"  index={s['index']} lang={t.get('language','?')} title={t.get('title','')}",
            file=sys.stderr,
        )
    raise SystemExit(2)


def extract_track(mkv: Path, stream_index: int, out: Path):
    subprocess.run(
        [
            "ffmpeg", "-hide_banner", "-v", "error", "-y",
            "-i", str(mkv), "-map", f"0:{stream_index}", "-c", "copy", str(out),
        ],
        check=True,
    )


def parse_events(ass_path: Path):
    events = []
    for line in ass_path.read_text(encoding="utf-8-sig").splitlines():
        if not line.startswith("Dialogue:"):
            continue
        p = line[9:].split(",", 9)
        if len(p) < 10:
            continue
        p = [x.strip() if i < 9 else x for i, x in enumerate(p)]
        events.append(p)
    return events


def build_tables(events, work: Path):
    with open(work / "src.tsv", "w", encoding="utf-8") as f:
        f.write("id\tstyle\tstart\ttext\n")
        for i, p in enumerate(events, 1):
            f.write(f"{i}\t{p[3]}\t{p[1]}\t{p[9]}\n")

    groups = OrderedDict()
    for p in events:
        raw = p[9]
        vis = TAG.sub("", raw).strip()
        if not vis or vis.startswith("m "):
            continue
        g = groups.setdefault(vis, {"n": 0, "styles": set(), "pos": 0})
        g["n"] += 1
        g["styles"].add(p[3])
        if "\\pos" in raw:
            g["pos"] = 1

    with open(work / "uniq.tsv", "w", encoding="utf-8") as f:
        f.write("id\tn\tstyle\tpos\ttext\n")
        for i, (vis, g) in enumerate(groups.items(), 1):
            f.write(f"{i}\t{g['n']}\t{','.join(sorted(g['styles']))}\t{g['pos']}\t{vis}\n")

    return len(events), len(groups)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mkv", required=True)
    ap.add_argument("--work", required=True)
    ap.add_argument("--title", default="Full Subtitles")
    ap.add_argument("--dub-title", default="Dubtitles")
    args = ap.parse_args()

    mkv = Path(args.mkv)
    work = Path(args.work)
    work.mkdir(parents=True, exist_ok=True)

    streams = ffprobe_streams(mkv)
    full = find_sub(streams, args.title)
    extract_track(mkv, full["index"], work / "full.ass")

    dub = None
    for s in streams:
        if s.get("codec_type") == "subtitle" and args.dub_title.lower() in s.get("tags", {}).get("title", "").lower():
            dub = s
            break
    if dub is not None:
        extract_track(mkv, dub["index"], work / "dub.ass")

    events = parse_events(work / "full.ass")
    n_events, n_groups = build_tables(events, work)
    print(f"full.ass: {n_events} событий, {n_groups} уникальных текстов")
    print(f"dub.ass: {'да' if dub is not None else 'нет'}")
    print(f"Записано: {work/'full.ass'}, {work/'src.tsv'}, {work/'uniq.tsv'}")


if __name__ == "__main__":
    main()
