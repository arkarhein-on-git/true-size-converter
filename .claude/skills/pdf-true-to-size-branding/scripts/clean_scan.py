#!/usr/bin/env python3
"""
Clean a scanned chart/document image to a pure white background WITHOUT
moving or altering any ink pixels. Designed for true-to-size charts where
geometry must be preserved exactly.

Usage:
    python clean_scan.py input.png output.png [--top N] [--bottom N] [--left N] [--right N]

The --top/--bottom/--left/--right values are pixel boundaries OUTSIDE of which
everything is whitened (use them to kill scanner edge strips, creases, and
unwanted footers). Find them first by profiling dark-pixel counts per row/col.

Pipeline:
  1. Remove green/colored pen marks (channel-dominance test)
  2. Whiten margins outside the supplied content box
  3. Keep only pixels within 4px of genuine ink (L<150); whiten all stray
     mid-gray noise (creases, shadows, smudges)
  4. Inside protected zones, snap light halos (L>=218) to pure white
  5. VERIFY: count ink pixels (L<120) before/after in the content box —
     must be identical with zero pixels moved or lost. Exits nonzero if not.
"""
import sys
import argparse
import numpy as np
from PIL import Image
from scipy import ndimage


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("output")
    ap.add_argument("--top", type=int, default=0)
    ap.add_argument("--bottom", type=int, default=None, help="rows >= this are whitened")
    ap.add_argument("--left", type=int, default=0)
    ap.add_argument("--right", type=int, default=None, help="cols >= this are whitened")
    args = ap.parse_args()

    rgb = np.array(Image.open(args.input).convert("RGB")).astype(np.int16)
    g_orig = np.array(Image.open(args.input).convert("L"))
    H, W = g_orig.shape
    bottom = args.bottom if args.bottom is not None else H
    right = args.right if args.right is not None else W

    out = rgb.copy()

    # 1) remove green/colored pen marks
    greenish = (rgb[..., 1] > rgb[..., 0] + 22) & (rgb[..., 1] > rgb[..., 2] + 22)
    out[greenish] = 255

    # 2) whiten margins
    out[:args.top, :] = 255
    out[bottom:, :] = 255
    out[:, :args.left] = 255
    out[:, right:] = 255

    # 3) protect ink + anti-aliased edges; whiten everything else
    g2 = np.array(Image.fromarray(out.astype(np.uint8)).convert("L"))
    seeds = g2 < 150
    keep = ndimage.binary_dilation(seeds, iterations=4)
    out[~keep] = 255

    # 4) snap light halos inside protected zones to white
    g3 = np.array(Image.fromarray(out.astype(np.uint8)).convert("L"))
    out[keep & (g3 >= 218)] = 255

    clean = out.astype(np.uint8)
    Image.fromarray(clean).save(args.output)

    # 5) geometry verification
    g4 = np.array(Image.fromarray(clean).convert("L"))
    box = (slice(args.top, bottom), slice(args.left, right))
    ink_before = g_orig[box] < 120
    ink_after = g4[box] < 120
    lost = int((ink_before & ~ink_after).sum())
    print(f"ink pixels before/after: {int(ink_before.sum())} / {int(ink_after.sum())}")
    print(f"ink pixels moved or lost: {lost}")
    if lost != 0:
        print("FAIL: ink geometry changed — do not ship this output.")
        sys.exit(1)
    print("PASS: ink geometry preserved exactly.")


if __name__ == "__main__":
    main()
