#!/usr/bin/env python3
"""
Swap the crooked raster front (page 0) of every bangle duplex for the clean
vector front chart, keeping each duplex's already-good vector back (page 1).

Front source: bangle_front_chart_raw.pdf (612x792) / _bleed.pdf (630x810),
first watermarked with the TABRIJA logo via the branding skill's overlay_logo.py
so it matches the back. Nothing is rescaled; page sizes are preserved.

Run from the bangle_inches_and_mm folder after make_bangle_front_chart.py.
"""
import os
import subprocess
import sys
import fitz  # PyMuPDF

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
HERE = os.path.dirname(os.path.abspath(__file__))
OVERLAY = os.path.join(ROOT, ".claude", "skills", "pdf-true-to-size-branding",
                       "scripts", "overlay_logo.py")

# (duplex path relative to ROOT, which front size it needs)
DUPLEXES = [
    ("bangle_acrylic/Tabrija_Bangle_Sizer_Duplex_acrylic.pdf",       "trim"),
    ("bangle_acrylic/Tabrija_Bangle_Sizer_Duplex_acrylic_bleed.pdf", "bleed"),
    ("bangle_inches_and_mm/Tabrija_Flex_Bangle_Duplex.pdf",          "trim"),
    ("bangle_inches_and_mm/Tabrija_Flex_Bangle_Duplex_Inches.pdf",   "trim"),
]

# 8 ovals: exact (label, W_mm, H_mm) -- must measure true-to-size on the new front
OVALS = [
    ("6 INCH", 52.81, 44.01), ("6.25 INCH", 55.01, 45.84),
    ("6.5 INCH", 57.21, 47.68), ("6.75 INCH", 59.41, 49.51),
    ("7 INCH", 61.61, 51.34), ("7.25 INCH", 63.81, 53.18),
    ("7.5 INCH", 66.01, 55.01), ("7.75 INCH", 68.21, 56.85),
]
COL_CX = [170, 442]
ROW_CY = [668, 496, 318, 120]          # keep in sync with make_bangle_front_chart.py
MM = 72.0 / 25.4


def watermark(src, dst):
    r = subprocess.run([sys.executable, OVERLAY, src, dst, "--mode", "watermark"],
                       capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout, r.stderr)
        raise SystemExit("overlay_logo.py failed on " + src)
    print("  watermark:", r.stdout.strip())


def verify_true_to_size(front_pdf, bleed):
    """Measure each oval along its own midlines (row y=cy for width, column
    x=cx for height) so dimension ticks/labels at the extremes can't skew it.
    bbox measures the OUTER edge of the 1.1pt (~0.39mm) stroke, so a correct
    path reads spec..spec+~0.5mm; undersized or oversized both fail."""
    import numpy as np
    off = 9.0 if bleed else 0.0     # bled sheet shifts trim content by +9,+9
    DPI = 600
    d = fitz.open(front_pdf)
    pm = d[0].get_pixmap(dpi=DPI)
    a = np.frombuffer(pm.samples, dtype=np.uint8).reshape(pm.height, pm.width, pm.n)
    dark = a[:, :, :3].mean(2) < 110
    ppmm = DPI / 25.4
    ppt = DPI / 72.0
    Hpx = pm.height
    ok = True
    for i, (label, w_mm, h_mm) in enumerate(OVALS):
        cx = COL_CX[i % 2] + off
        cy = ROW_CY[i // 2] + off
        w = w_mm * MM
        h = h_mm * MM
        row = Hpx - int(cy * ppt)                     # image row at the oval's vertical centre
        xlo = int((cx - w / 2 - 2) * ppt); xhi = int((cx + w / 2 + 2) * ppt)
        xs = np.where(dark[row, xlo:xhi])[0]
        col = int(cx * ppt)                           # image col at the oval's horizontal centre
        ylo = Hpx - int((cy + h / 2 + 2) * ppt); yhi = Hpx - int((cy - h / 2 - 2) * ppt)
        ys = np.where(dark[ylo:yhi, col])[0]
        mw = (xs.max() - xs.min()) / ppmm if len(xs) else 0.0
        mh = (ys.max() - ys.min()) / ppmm if len(ys) else 0.0
        good = -0.1 <= (mw - w_mm) <= 0.6 and -0.1 <= (mh - h_mm) <= 0.6
        ok = ok and good
        print("  %-9s meas %.2f x %.2f  spec %.2f x %.2f  %s"
              % (label, mw, mh, w_mm, h_mm, "PASS" if good else "FAIL"))
    return ok


def main():
    raw_trim = os.path.join(HERE, "bangle_front_chart_raw.pdf")
    raw_bleed = os.path.join(HERE, "bangle_front_chart_raw_bleed.pdf")
    wm_trim = os.path.join(HERE, "bangle_front_chart_trim.pdf")
    wm_bleed = os.path.join(HERE, "bangle_front_chart_bleed.pdf")

    print("Watermarking fronts:")
    watermark(raw_trim, wm_trim)
    watermark(raw_bleed, wm_bleed)

    # Measure geometry on the RAW fronts: the watermark's faint glyphs would
    # otherwise contaminate the ellipse crop, and overlay_logo.py already
    # guarantees it never rescales (asserts MediaBox byte-identical).
    print("\nVerifying true-to-size (raw geometry):")
    if not (verify_true_to_size(raw_trim, False) and verify_true_to_size(raw_bleed, True)):
        raise SystemExit("true-to-size check FAILED -- not assembling")

    fronts = {"trim": wm_trim, "bleed": wm_bleed}
    print("\nAssembling duplexes (new front + existing back):")
    for rel, size in DUPLEXES:
        path = os.path.join(ROOT, rel)
        if not os.path.exists(path):
            print("  SKIP (missing):", rel); continue
        old = fitz.open(path)
        back = old[1]                          # keep the good vector back
        front = fitz.open(fronts[size])
        out = fitz.open()
        out.insert_pdf(front, from_page=0, to_page=0)   # new page 0
        out.insert_pdf(old, from_page=1, to_page=1)     # original page 1
        # size sanity: both pages must equal the original page rects
        assert tuple(round(v) for v in out[0].rect) == tuple(round(v) for v in old[0].rect), rel
        assert tuple(round(v) for v in out[1].rect) == tuple(round(v) for v in back.rect), rel
        out.save(path + ".tmp", garbage=4, deflate=True)
        out.close(); old.close(); front.close()
        os.replace(path + ".tmp", path)
        print("  rebuilt:", rel)

    print("\nDONE.")


if __name__ == "__main__":
    main()
