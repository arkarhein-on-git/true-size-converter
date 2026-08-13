#!/usr/bin/env python3
"""Verify the bangle sizer back page is true-to-size and render a preview.

Usage: python verify_bangle_sizer.py [sizer.pdf]  (default: Tabrija_Bangle_Sizer_Back.pdf)

Checks the page is exactly US Letter (612x792 pt), then renders at 300 dpi
and independently measures TWO features drawn by make_bangle_sizer_back.py:
  1. the 50 mm calibration bar (horizontal, at PDF y = cy, cy computed from
     the generator's own layout -- located by scanning for the bar's dark row)
  2. the ruler's continuous 0->200 mm spine (vertical, at x = SPINE_X, just
     below the header) -- located by scanning a narrow column strictly to
     the LEFT of the spine's centerline, which the tick marks (which start
     exactly at the spine's x and extend rightward, no left bleed) never
     reach, so this column shows ONLY the spine's own ink.
Exits nonzero on any failure.
"""
import sys
import fitz  # pymupdf

MM = 72.0 / 25.4
SRC = sys.argv[1] if len(sys.argv) > 1 else "Tabrija_Bangle_Sizer_Back.pdf"

# geometry constants -- must match make_bangle_sizer_back.py
W_PT, H_PT = 612.0, 792.0
SPINE_X = 6 * MM
RULER_TOP_Y = H_PT - 76 - 8
SPINE_MM_MAX = 200
CALIBRATION_CY = 92

doc = fitz.open(SRC)
print("file:", SRC, "| pages:", doc.page_count)
ok = True
for i, page in enumerate(doc):
    r = page.rect
    print(f"page {i+1}: MediaBox = {r.width:.2f} x {r.height:.2f} pt "
          f"({r.width/72:.3f} x {r.height/72:.3f} in)")
    if round(r.width, 2) != 612.00 or round(r.height, 2) != 792.00:
        print("  FAIL: not exactly US Letter 612x792")
        ok = False

DPI = 300
ppp = DPI / 72.0
page = doc[0]
pix = page.get_pixmap(dpi=DPI, colorspace=fitz.csGRAY)
exp_w, exp_h = round(612 * ppp), round(792 * ppp)
print(f"\npage1 raster @{DPI}dpi: {pix.width} x {pix.height} px (expect {exp_w} x {exp_h})")
if (pix.width, pix.height) != (exp_w, exp_h):
    print("  FAIL: raster size != page points -> scale is off")
    ok = False

PXW, PXH = pix.width, pix.height


def hdarkrun(row):
    """Longest continuous run of dark pixels along a horizontal row."""
    best = cur = 0
    for x in range(PXW):
        if pix.pixel(x, row)[0] < 160:
            cur += 1
            best = max(best, cur)
        else:
            cur = 0
    return best


def vdarkrun(col):
    """Longest continuous run of dark pixels down a vertical column."""
    best = cur = 0
    for y in range(PXH):
        if pix.pixel(col, y)[0] < 160:
            cur += 1
            best = max(best, cur)
        else:
            cur = 0
    return best


# ---- 1) 50 mm calibration bar (horizontal, drawn at fixed PDF y = CALIBRATION_CY) ----
center_row = round((H_PT - CALIBRATION_CY) * ppp)
best_run = max(hdarkrun(row) for row in range(center_row - 6, center_row + 7))
expected_bar = 50 * MM * ppp
print(f"\n50 mm calibration bar: measured {best_run} px near row {center_row}, "
      f"expected {expected_bar:.1f} px")
err_mm = abs(best_run - expected_bar) / (MM * ppp)
print(f"  -> deviation {err_mm:.3f} mm")
if err_mm > 0.6:
    print("  FAIL: calibration bar length off by >0.6 mm")
    ok = False

# ---- 2) ruler 0->200 mm spine (vertical) ----
spine_col = round(SPINE_X * ppp)
scan_cols = [spine_col - 2, spine_col - 1]   # strictly left of spine centerline
best_vrun = max(vdarkrun(col) for col in scan_cols)
expected_spine = SPINE_MM_MAX * MM * ppp
print(f"\nruler 0->{SPINE_MM_MAX} mm spine: measured {best_vrun} px, "
      f"expected {expected_spine:.1f} px")
err_mm2 = abs(best_vrun - expected_spine) / (MM * ppp)
print(f"  -> deviation {err_mm2:.3f} mm")
if err_mm2 > 0.6:
    print("  FAIL: ruler spine length off by >0.6 mm")
    ok = False

p = page.get_pixmap(dpi=150)
p.save("preview_bangle_back.png")
print(f"\nwrote preview_bangle_back.png ({p.width}x{p.height})")

print("\nRESULT:", "PASS - true to size" if ok else "FAIL")
sys.exit(0 if ok else 1)
