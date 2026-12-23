#!/usr/bin/env python3
"""Maze live-wallpaper concepts as SVG.   python3 build.py <out-dir> [name ...]"""
import os, subprocess, sys
from multiprocessing import Pool
import importlib
SC = {}
for m, k in (("scenes_maze", "MAZE"),):
    SC.update(getattr(importlib.import_module(m), k))
def one(a):
    out, k = a; p = os.path.join(out, k + ".svg"); SC[k]().save(p)
    os.makedirs(os.path.join(out, "onizleme"), exist_ok=True)
    subprocess.run(["rsvg-convert", "--unlimited", "-w", "1920", p, "-o", os.path.join(out, "onizleme", k + ".png")], check=True)
if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    ks = [k for k in SC if not sys.argv[2:] or any(q in k for q in sys.argv[2:])]
    with Pool(12) as p: p.map(one, [(out, k) for k in ks], 1)
