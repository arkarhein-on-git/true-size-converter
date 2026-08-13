#!/usr/bin/env python3
"""Verify a generated sizer PDF is true-to-size and render previews.

Usage: python verify_sizer.py [sizer.pdf]   (default: Tabrija_Ring_Sizer.pdf)
Checks every page is exactly US Letter (612x792 pt), then renders page 1 at
300 dpi and measures the 50 mm calibration line drawn by make_ring_sizer.py
(at PDF y = H-96). Exits nonzero on any failure.
"""
import sys
import fitz  # pymupdf

MM = 72.0 / 25.4
SRC = sys.argv[1] if len(sys.argv) > 1 else "Tabrija_Ring_Sizer.pdf"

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

W = pix.width
center_row = round(96 * ppp)
def darkrun(row):
    best = cur = 0
    for x in range(W):
        if pix.pixel(x, row)[0] < 160:
            cur += 1
            best = max(best, cur)
        else:
            cur = 0
    return best

best_run = max(darkrun(row) for row in range(center_row - 6, center_row + 7))
expected = 50 * MM * ppp
print(f"\n50 mm calibration line: measured {best_run} px, expected {expected:.1f} px")
err_mm = abs(best_run - expected) / (MM * ppp)
print(f"  -> deviation {err_mm:.3f} mm")
if err_mm > 0.6:
    print("  FAIL: calibration line length off by >0.6 mm")
    ok = False

for i, page in enumerate(doc):
    p = page.get_pixmap(dpi=150)
    p.save(f"preview_page{i+1}.png")
    print(f"wrote preview_page{i+1}.png ({p.width}x{p.height})")

print("\nRESULT:", "PASS - true to size" if ok else "FAIL")
sys.exit(0 if ok else 1)
