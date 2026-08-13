#!/usr/bin/env python3
"""Verify the inches-primary bangle sizer back page (acrylic handout) is true-to-size.

Usage: python verify_bangle_sizer_inches.py [sizer.pdf]  (default: Tabrija_Bangle_Sizer_Back_Inches.pdf)

Checks the page is exactly US Letter (612x792 pt), then renders at 300 dpi
and independently measures the permanent right-edge ruler's continuous
0->8 in spine (vertical, at x = RULER_R_SPINE_X), which must span exactly
576.0 pt (8 * 72). Constants are imported from the generator itself so the
two files can't drift apart. Exits nonzero on any failure.
"""
import sys
import fitz  # pymupdf

from make_bangle_sizer_back_inches import IN, RULER_R_SPINE_X, RULER_R_IN, BLEED, PAGE_W, PAGE_H

SRC = sys.argv[1] if len(sys.argv) > 1 else "Tabrija_Bangle_Sizer_Back_Inches.pdf"

W_PT, H_PT = PAGE_W, PAGE_H            # bled sheet (630 x 810); trim is 612 x 792
SPINE_X = RULER_R_SPINE_X + BLEED     # content is translated by BLEED on the sheet
SPINE_IN_MAX = RULER_R_IN
assert SPINE_IN_MAX * IN == 576.0, "ruler must be exactly 8.000 in (576 pt)"

doc = fitz.open(SRC)
print("file:", SRC, "| pages:", doc.page_count)
ok = True
for i, pg in enumerate(doc):
    r = pg.rect
    print(f"page {i+1}: MediaBox = {r.width:.2f} x {r.height:.2f} pt "
          f"({r.width/72:.3f} x {r.height/72:.3f} in) | TrimBox = "
          f"{pg.trimbox.width:.2f} x {pg.trimbox.height:.2f} pt")
    if round(r.width, 2) != round(PAGE_W, 2) or round(r.height, 2) != round(PAGE_H, 2):
        print(f"  FAIL: sheet not {PAGE_W:.0f}x{PAGE_H:.0f} (Letter + 1/8 in bleed all sides)")
        ok = False
    if round(pg.trimbox.width, 2) != 612.00 or round(pg.trimbox.height, 2) != 792.00:
        print("  FAIL: TrimBox not exactly US Letter 612x792 (true-to-size finished cut)")
        ok = False

DPI = 300
ppp = DPI / 72.0
page = doc[0]
pix = page.get_pixmap(dpi=DPI, colorspace=fitz.csGRAY)
exp_w, exp_h = round(PAGE_W * ppp), round(PAGE_H * ppp)
print(f"\npage1 raster @{DPI}dpi: {pix.width} x {pix.height} px (expect {exp_w} x {exp_h})")
if (pix.width, pix.height) != (exp_w, exp_h):
    print("  FAIL: raster size != page points -> scale is off")
    ok = False

PXW, PXH = pix.width, pix.height


def hdarkrun(row):
    best = cur = 0
    for x in range(PXW):
        if pix.pixel(x, row)[0] < 160:
            cur += 1
            best = max(best, cur)
        else:
            cur = 0
    return best


def vdarkrun(col):
    best = cur = 0
    for y in range(PXH):
        if pix.pixel(col, y)[0] < 160:
            cur += 1
            best = max(best, cur)
        else:
            cur = 0
    return best


MM = 72.0 / 25.4  # for reporting deviation in mm, same tolerance convention as the mm sizer

# ---- right-edge ruler: continuous 0->8 in spine (vertical), must be 576.0 pt ----
# scan just to the right of the spine (away from the inward-pointing ticks)
spine_col = round(SPINE_X * ppp)
scan_cols = [spine_col + 1, spine_col + 2]
best_vrun = max(vdarkrun(col) for col in scan_cols)
expected_spine = SPINE_IN_MAX * IN * ppp
print(f"\nruler 0->{SPINE_IN_MAX} in spine: measured {best_vrun} px, "
      f"expected {expected_spine:.1f} px  (span must be exactly 576.0 pt)")
err_mm2 = abs(best_vrun - expected_spine) / (MM * ppp)
print(f"  -> deviation {err_mm2:.3f} mm")
if err_mm2 > 0.6:
    print("  FAIL: ruler spine length off by >0.6 mm equivalent (expect exactly 576.0 pt)")
    ok = False

p = page.get_pixmap(dpi=150)
p.save("preview_bangle_back_inches.png")
print(f"\nwrote preview_bangle_back_inches.png ({p.width}x{p.height})")

print("\nRESULT:", "PASS - true to size" if ok else "FAIL")
sys.exit(0 if ok else 1)
