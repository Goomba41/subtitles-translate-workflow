#!/usr/bin/env python3
"""Собирает статические Shantell Sans Bold/Light из variable-шрифта.

Пример:
  python scripts/make_shantell_instances.py \
    --variable materials/fonts/ShantellSans-Variable.ttf \
    --out-dir materials/fonts
"""
import argparse
from pathlib import Path

from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont


def make(src: Path, out: Path, weight: int, family: str, bnce: int, infm: int):
    f = TTFont(src)
    inst = instantiateVariableFont(f, {"wght": weight, "BNCE": bnce, "INFM": infm, "SPAC": 0})
    for rec in inst["name"].names:
        if rec.nameID == 1:
            rec.string = family
        elif rec.nameID == 2:
            rec.string = "Bold" if weight >= 600 else "Regular"
        elif rec.nameID == 4:
            rec.string = f"{family} {'Bold' if weight >= 600 else 'Regular'}".strip()
        elif rec.nameID == 6:
            rec.string = family.replace(" ", "") + ("-Bold" if weight >= 600 else "-Light")
        elif rec.nameID == 16:
            rec.string = family
    inst["OS/2"].usWeightClass = weight
    if weight >= 600:
        inst["OS/2"].fsSelection = (inst["OS/2"].fsSelection & ~(1 << 6)) | (1 << 5)
        inst["head"].macStyle |= 1
    else:
        inst["OS/2"].fsSelection = (inst["OS/2"].fsSelection & ~(1 << 5)) | (1 << 6)
        inst["head"].macStyle &= ~1
    out.parent.mkdir(parents=True, exist_ok=True)
    inst.save(out)
    print(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--variable", required=True)
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()
    src = Path(args.variable)
    out_dir = Path(args.out_dir)
    make(src, out_dir / "ShantellSans-Bold.ttf", 700, "Shantell Sans", 40, 50)
    make(src, out_dir / "ShantellSans-Light.ttf", 350, "Shantell Sans Light", 20, 40)


if __name__ == "__main__":
    main()
