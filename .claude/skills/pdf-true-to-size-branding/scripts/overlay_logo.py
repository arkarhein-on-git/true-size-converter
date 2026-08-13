#!/usr/bin/env python3
"""
Overlay any logo onto a PDF while preserving exact page size and scale.
Never transforms or rescales existing page content — only merges an overlay
of the IDENTICAL page size on top. Works on single- or multi-page PDFs and
any page dimensions (it reads each page's own MediaBox).

Usage:
    # faint repeating watermark on every page (default 15% opacity, 3 rows)
    python overlay_logo.py in.pdf out.pdf --mode watermark [--opacity 0.15] [--rows 3] [--width 520]

    # single logo rotated 90deg, centered in a vertical white corridor
    python overlay_logo.py in.pdf out.pdf --mode center --x 322.5 --logo-width 44

    # horizontal logo at a fixed point (e.g. footer/margin)
    python overlay_logo.py in.pdf out.pdf --mode place --x 306 --y 40 --width 200

Options:
    --logo PATH   any transparent PNG (run prep_logo.py first). Defaults to the
                  bundled TABRIJA logo if present.
    --pages SPEC  which pages to brand: 'all' (default), '1', or '1,3,5'.
    --width PT    logo width in points for watermark/place modes.
    --logo-width  rotated logo SHORT side in points for center mode.

Verifies every output page's MediaBox is byte-identical to its input.
"""
import argparse
import os
import sys
import numpy as np
from PIL import Image
from reportlab.pdfgen import canvas
from pypdf import PdfReader, PdfWriter

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_LOGO = os.path.join(HERE, "..", "assets", "Tabrija_Logo_Transparent.png")


def faded(logo_path, opacity, out_path):
    im = np.array(Image.open(logo_path).convert("RGBA")).astype(np.float64)
    im[..., 3] *= opacity
    Image.fromarray(im.astype(np.uint8)).save(out_path)
    return out_path


def parse_pages(spec, n):
    if spec == "all":
        return set(range(n))
    return {int(p) - 1 for p in spec.split(",") if p.strip()}


def build_overlay(mode, W, H, logo, AR, args, faded_png):
    overlay_path = "/tmp/_overlay.pdf"
    c = canvas.Canvas(overlay_path, pagesize=(W, H))
    if mode == "watermark":
        wm_w = args.width
        wm_h = wm_w / AR
        for i in range(args.rows):
            yc = H * (i + 1) / (args.rows + 1)
            c.drawImage(faded_png, (W - wm_w) / 2, yc - wm_h / 2,
                        width=wm_w, height=wm_h, mask="auto")
    elif mode == "center":
        cx = args.x if args.x is not None else W / 2
        cy = args.y if args.y is not None else H / 2
        lw = args.logo_width
        ll = lw * AR
        c.saveState()
        c.translate(cx, cy)
        c.rotate(90)
        c.drawImage(logo, -ll / 2, -lw / 2, width=ll, height=lw, mask="auto")
        c.restoreState()
    else:  # place
        w = args.width
        h = w / AR
        cx = args.x if args.x is not None else W / 2
        cy = args.y if args.y is not None else H - 30
        c.drawImage(logo, cx - w / 2, cy - h / 2, width=w, height=h, mask="auto")
    c.showPage()
    c.save()
    return overlay_path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("output")
    ap.add_argument("--mode", choices=["watermark", "center", "place"], required=True)
    ap.add_argument("--logo", default=DEFAULT_LOGO)
    ap.add_argument("--pages", default="all")
    ap.add_argument("--opacity", type=float, default=0.15)
    ap.add_argument("--rows", type=int, default=3)
    ap.add_argument("--width", type=float, default=520.0)
    ap.add_argument("--logo-width", type=float, default=44.0)
    ap.add_argument("--x", type=float, default=None)
    ap.add_argument("--y", type=float, default=None)
    args = ap.parse_args()

    if not os.path.exists(args.logo):
        print(f"FAIL: logo not found: {args.logo}. Pass --logo or run prep_logo.py.")
        sys.exit(1)

    base = PdfReader(args.input)
    n = len(base.pages)
    targets = parse_pages(args.pages, n)
    logo_img = Image.open(args.logo)
    AR = logo_img.width / logo_img.height
    faded_png = faded(args.logo, args.opacity, "/tmp/_logo_faded.png") if args.mode == "watermark" else None

    mb_before = [tuple(p.mediabox) for p in base.pages]
    writer = PdfWriter()
    for i, page in enumerate(base.pages):
        if i in targets:
            W, H = float(page.mediabox.width), float(page.mediabox.height)
            ov = build_overlay(args.mode, W, H, args.logo, AR, args, faded_png)
            page.merge_page(PdfReader(ov).pages[0])  # no transform, no scaling
        writer.add_page(page)
    with open(args.output, "wb") as f:
        writer.write(f)

    out = PdfReader(args.output)
    ok = True
    for i, p in enumerate(out.pages):
        if tuple(p.mediabox) != mb_before[i]:
            print(f"FAIL: page {i+1} size changed {mb_before[i]} -> {tuple(p.mediabox)}")
            ok = False
    if not ok:
        sys.exit(1)
    W0, H0 = mb_before[0][2], mb_before[0][3]
    print(f"PASS: all {n} page size(s) preserved; branded {len(targets)} page(s). "
          f"Page 1 = {float(W0)/72:.2f} x {float(H0)/72:.2f} in.")


if __name__ == "__main__":
    main()
