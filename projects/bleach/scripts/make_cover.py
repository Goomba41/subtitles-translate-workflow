#!/usr/bin/env python3
"""Обложка эпизода в стиле Concentrated Bleach (1920×1080).

Пример:
  python scripts/make_cover.py --episode 03 --title НАЧАЛО
"""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

PROJECT = Path(__file__).resolve().parent.parent
W, H = 1920, 1080
CX, CY = W // 2, H // 2
RED = (227, 59, 59)
WHITE = (255, 255, 255)
LIGHT = (242, 242, 242)
MUTED = (232, 232, 232)


def background():
    y, x = np.mgrid[0:H, 0:W]
    r = np.sqrt((x - CX) ** 2 + (y - CY) ** 2)
    r = r / np.sqrt(CX**2 + CY**2) * 1100
    stops = [(0, (21, 8, 17)), (300, (15, 6, 13)), (600, (9, 5, 9)),
             (900, (4, 3, 6)), (1100, (2, 2, 5))]
    xs = [s[0] for s in stops]
    arr = np.zeros((H, W, 3), dtype=np.uint8)
    for ch in range(3):
        ys = [s[1][ch] for s in stops]
        arr[:, :, ch] = np.interp(r, xs, ys).astype(np.uint8)
    return Image.fromarray(arr, "RGB")


def draw_centered(draw, text, font, fill, top):
    bbox = font.getbbox(text)
    width = bbox[2] - bbox[0]
    x = CX - width / 2 - bbox[0]
    draw.text((x, top), text, font=font, fill=fill, anchor="lt")


def draw_tracked(draw, text, font, fill, top, height, target_width):
    widths = [font.getlength(ch) for ch in text]
    spacing = (target_width - sum(widths)) / (len(text) - 1)
    total = sum(widths) + spacing * (len(text) - 1)
    x = CX - total / 2
    baseline = top + height
    for ch in text:
        draw.text((x, baseline), ch, font=font, fill=fill, anchor="ls")
        x += font.getlength(ch) + spacing


def build(episode: str, title: str, number: str, out: Path, audio: str, subs: str):
    img = background()
    logo_path = PROJECT / "materials" / "logo.png"
    if logo_path.exists():
        logo = Image.open(logo_path).convert("RGBA").resize((760, 151), Image.LANCZOS)
        img.paste(logo, (580, 55), logo)

    draw = ImageDraw.Draw(img)
    paper = ImageFont.truetype(str(PROJECT / "materials/fonts/PaperJohnnyEinsRU.ttf"), 152)
    title_font = ImageFont.truetype(str(PROJECT / "materials/fonts/PaperJohnnyEinsRU.ttf"), 109)
    lib_path = Path("/usr/share/fonts/liberation/LiberationSans-Regular.ttf")
    lib = ImageFont.truetype(str(lib_path), 40) if lib_path.exists() else paper
    pt = ImageFont.truetype(str(PROJECT / "materials/fonts/PTSans-Bold.ttf"), 26)

    draw_tracked(draw, "CONCENTRATED", lib, LIGHT, 224, 28, 753)
    draw_centered(draw, number, paper, RED, 446)
    draw_centered(draw, title, title_font, WHITE, 640)

    for i, line in enumerate((f"озвучание — {audio}", f"субтитры — {subs}")):
        bbox = pt.getbbox(line)
        w = bbox[2] - bbox[0]
        draw.text((CX - w / 2 - bbox[0], 972 + i * 35), line,
                  font=pt, fill=MUTED, anchor="lt")

    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out)
    print(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode", required=True, help="номер эпизода, например 03")
    ap.add_argument("--title", required=True, help="название серии, например НАЧАЛО")
    ap.add_argument("--number", default=None, help="номер на обложке (по умолчанию = episode)")
    ap.add_argument("--audio", default="ja, en")
    ap.add_argument("--subs", default="rus 0+/18+, en, fr")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    out = Path(args.out) if args.out else (
        PROJECT / "materials" / "covers" / f"episode-{args.episode}.png")
    build(args.episode, args.title, args.number or args.episode, out,
          args.audio, args.subs)


if __name__ == "__main__":
    main()
