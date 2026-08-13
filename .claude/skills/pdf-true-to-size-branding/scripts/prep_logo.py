#!/usr/bin/env python3
"""
Prepare ANY logo for clean overlay use by turning its solid background
transparent — works for black, white, or any single-color background, and
passes through logos that are already transparent.

Usage:
    python prep_logo.py raw_logo.png logo_transparent.png [--bg auto|black|white|R,G,B] [--softness 45] [--trim]

Why this exists: logos arrive with different backgrounds. TABRIJA's master is
on solid black (needs luminance alpha + un-premultiply to de-fringe). Most
other stores' logos are on white. This auto-detects the background from the
image corners and chroma-keys it out, so the SAME tool works for every brand.

Method:
  - Sample the four corners to detect the background color (unless overridden).
  - alpha = clip(distance(pixel, bg) / softness, 0, 1)  -> chroma key.
  - If bg is dark, un-premultiply (c/alpha) to restore true colors and remove
    the dark halo that compositing-on-black leaves around anti-aliased edges.
  - Optionally --trim transparent borders so placement math is exact.
"""
import argparse
import sys
import numpy as np
from PIL import Image


def detect_bg(rgb):
    h, w, _ = rgb.shape
    k = max(3, min(h, w) // 50)
    corners = np.concatenate([
        rgb[:k, :k].reshape(-1, 3), rgb[:k, -k:].reshape(-1, 3),
        rgb[-k:, :k].reshape(-1, 3), rgb[-k:, -k:].reshape(-1, 3),
    ])
    return np.median(corners, axis=0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("output")
    ap.add_argument("--bg", default="auto",
                    help="auto | black | white | 'R,G,B' background color")
    ap.add_argument("--softness", type=float, default=45.0,
                    help="edge softness; higher = more aggressive removal")
    ap.add_argument("--trim", action="store_true",
                    help="crop fully-transparent borders after keying")
    args = ap.parse_args()

    src = Image.open(args.input)

    # already transparent? pass through (optionally trim)
    if src.mode in ("RGBA", "LA") and np.array(src.convert("RGBA"))[..., 3].min() < 250:
        out = np.array(src.convert("RGBA"))
    else:
        rgb = np.array(src.convert("RGB")).astype(np.float64)
        if args.bg == "auto":
            bg = detect_bg(rgb.astype(np.uint8))
        elif args.bg == "black":
            bg = np.array([0, 0, 0])
        elif args.bg == "white":
            bg = np.array([255, 255, 255])
        else:
            bg = np.array([float(x) for x in args.bg.split(",")])
        print(f"background color: {bg.round(1).tolist()}")

        dist = np.sqrt(((rgb - bg) ** 2).sum(axis=2))
        alpha = np.clip(dist / args.softness, 0, 1)

        out_rgb = rgb.copy()
        if bg.max() < 60:  # dark background -> un-premultiply to de-fringe
            nz = alpha > 0.02
            for c in range(3):
                out_rgb[..., c][nz] = np.clip(rgb[..., c][nz] / alpha[nz], 0, 255)
        out = np.dstack([out_rgb, alpha * 255]).astype(np.uint8)
        out[alpha <= 0.02] = 0

    if args.trim:
        a = out[..., 3]
        ys, xs = np.where(a > 10)
        if len(xs):
            out = out[ys.min():ys.max() + 1, xs.min():xs.max() + 1]

    Image.fromarray(out, "RGBA").save(args.output)
    a = out[..., 3]
    print(f"saved {args.output}  size={out.shape[1]}x{out.shape[0]}  "
          f"opaque_px={(a > 200).sum()}  aspect={out.shape[1]/out.shape[0]:.3f}")
    if (a > 10).sum() == 0:
        print("FAIL: result is fully transparent — wrong --bg or --softness.")
        sys.exit(1)
    print("PASS: logo prepared with transparency.")


if __name__ == "__main__":
    main()
