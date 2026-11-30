#!/usr/bin/env python3
"""Собирает обложку эп. 02 в стиле эп. 01 (1920×1080)."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

project = Path(__file__).resolve().parents[3]
fonts = project / "materials" / "fonts"
out = project / "materials" / "covers" / "episode-02.png"
out.parent.mkdir(parents=True, exist_ok=True)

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


def main():
    img = background()
    logo = Image.open(project / "materials" / "logo.png").convert("RGBA")
    logo = logo.resize((760, 151), Image.LANCZOS)
    img.paste(logo, (580, 55), logo)

    draw = ImageDraw.Draw(img)
    paper = ImageFont.truetype(str(fonts / "PaperJohnnyEinsRU.ttf"), 152)
    title = ImageFont.truetype(str(fonts / "PaperJohnnyEinsRU.ttf"), 109)
    lib = ImageFont.truetype("/usr/share/fonts/liberation/LiberationSans-Regular.ttf", 40)
    pt = ImageFont.truetype(str(fonts / "PTSans-Bold.ttf"), 26)

    draw_tracked(draw, "CONCENTRATED", lib, LIGHT, 224, 28, 753)
    draw_centered(draw, "02", paper, RED, 446)
    draw_centered(draw, "НАЧАЛО", title, WHITE, 640)

    for i, line in enumerate((
        "озвучание — ja, en",
        "субтитры — rus 0+/18+, en, fr",
    )):
        bbox = pt.getbbox(line)
        w = bbox[2] - bbox[0]
        draw.text((CX - w / 2 - bbox[0], 972 + i * 35), line,
                  font=pt, fill=MUTED, anchor="lt")

    img.save(out)
    print(out)


if __name__ == "__main__":
    main()
