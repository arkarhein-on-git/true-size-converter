---
name: pdf-true-to-size-branding
description: Add a logo or watermark to any PDF and clean up scanned documents while preserving exact print scale, page size, and dimensional accuracy — for ANY brand or store, not just TABRIJA. Use this skill whenever the user asks to brand, watermark, or add a logo to a PDF; clean, retouch, or whiten a scanned chart/document; or do anything involving "true to size", "actual size", "100% scale", print accuracy, or preserving measurement/dimension/shape quality. Works for size charts, diameter charts, ring/bangle sizers, line sheets, order forms, spec sheets, and any document that must print at exact dimensions. It can also GENERATE a true-to-size ring sizer / size chart from scratch (make_ring_sizer.py) — circles at exact US ring inner diameters, a mm ruler, a conversion table and a self-calibration bar. TABRIJA's logo is bundled as the zero-config default; for any other store, prep that store's logo first (prep_logo.py) and pass it with --logo.
---

# True-to-Size PDF Branding & Scan Cleanup (any brand)

Add branding or clean scans **without moving a single ink pixel or changing
page scale**, so measurement charts and spec sheets still print at actual size.
Brand-agnostic: the mechanics are universal; the logo is just an input.

## Core promise & iron rules

1. NEVER apply a scale/transform to existing page content. Brand only by
   merging an overlay page of the IDENTICAL page size on top
   (`page.merge_page(overlay)` in pypdf — never `merge_transformed_page`).
2. NEVER resample a scanned page. Work on the embedded image at its native
   resolution (`pdfimages -list` to find it) and place it back at the exact
   original point size for a 1:1 pixel mapping.
3. ALWAYS verify after every step (see Verification). The scripts exit nonzero
   on failure — never ship a failing output.
4. Scanned pages have an opaque white background, so a literal "behind the
   content" watermark is invisible. Use a low-opacity overlay ON TOP — it
   prints identically to a background watermark. Explain this if asked for a
   "background" watermark on a scan.

## Four scripts, four jobs

### 1. Prep any store's logo  → `scripts/prep_logo.py`
Turns a logo's solid background transparent so it overlays cleanly. Auto-detects
the background from the image corners; handles black, white, or any color, and
passes through already-transparent PNGs.
```bash
python scripts/prep_logo.py raw_logo.png logo_transparent.png            # auto-detect bg
python scripts/prep_logo.py raw_logo.png logo_transparent.png --bg white # force white bg
python scripts/prep_logo.py raw_logo.png logo_transparent.png --trim     # crop transparent border
```
TABRIJA's logo is already prepped in `assets/Tabrija_Logo_Transparent.png`, so
skip this step for TABRIJA. Do it once for each NEW store.

### 2. Brand the PDF  → `scripts/overlay_logo.py`
Any logo, any page size, single- or multi-page. Verifies every page's size is
unchanged.
```bash
# Faint repeating watermark on every page (15% opacity is the approved default)
python scripts/overlay_logo.py in.pdf out.pdf --mode watermark --opacity 0.15

# A different store's logo, only page 1
python scripts/overlay_logo.py in.pdf out.pdf --mode watermark \
    --logo acme_transparent.png --pages 1

# Single logo rotated 90deg, centered in a vertical white corridor
python scripts/overlay_logo.py in.pdf out.pdf --mode center --x 322.5 --logo-width 44

# Horizontal logo at a fixed point (footer/margin)
python scripts/overlay_logo.py in.pdf out.pdf --mode place --x 306 --y 40 --width 200
```
Opacity guidance: 7% reads as "too faded"; **15% is the approved default**; go
20–25% if asked for darker. Keep it light enough that lines/dimensions stay
legible.

### 3. Clean a scanned page  → `scripts/clean_scan.py`
Whitens background, creases, edge strips, unwanted footers, and colored pen
marks. Auto-verifies zero ink pixels moved or lost; exits 1 on failure.
```bash
pdfimages -list in.pdf            # find native resolution
pdfimages -png  in.pdf scan       # -> scan-000.png
# Profile dark-pixel counts per row/col to find content vs. artifact boundaries,
# leaving a safety gap, then:
python scripts/clean_scan.py scan-000.png scan_clean.png \
    --top 62 --bottom 2138 --left 220 --right 1688
# Rebuild: reportlab drawImage(0,0,width=W_pt,height=H_pt) at the EXACT original
# page size, then run overlay_logo.py for the watermark.
```

### 4. Generate a ring sizer / size chart  → `scripts/make_ring_sizer.py`
Builds a true-to-size **ring sizer** from scratch — no source PDF needed. Two
US-Letter pages: (1) circles at the exact inner diameter of US sizes 3–13 for
the "measure a ring you own" method, with a 50 mm self-calibration bar; (2) a
true-millimetre ruler for the wrap-and-measure method plus a full US / inner-Ø /
circumference conversion table. Everything is drawn in absolute points
(`MM = 72/25.4`) so it prints 1:1 at 100%. The most-purchased sizes (women avg
US 7, US 6.5 most common; men avg US 10) are flagged.
```bash
# 1) generate the unbranded sizer  -> ring_sizer_raw.pdf (612x792 pt)
python scripts/make_ring_sizer.py
# 2) brand it with the watermark (real logo, true-to-size preserved)
python scripts/overlay_logo.py ring_sizer_raw.pdf Tabrija_Ring_Sizer.pdf \
    --mode watermark --opacity 0.13 --width 460
# 3) verify scale + render previews
python scripts/verify_sizer.py Tabrija_Ring_Sizer.pdf
```
The title and palette are the TABRIJA preset constants at the top of the script
(`SIZES`, `POPULAR`, `GOLD/BROWN/CREAM`, the `header()` text) — edit those for
another brand; the ring-size geometry is universal. Note: the store's catalog
may be single-piece items with no size variants, so source the size range from
the US standard table here, not from Shopify.

### Verify a generated sizer  → `scripts/verify_sizer.py`
Renders with PyMuPDF, asserts every page is exactly 612×792 pt, and **measures
the 50 mm calibration line in pixels at 300 dpi** (must be within 0.6 mm). Also
writes `preview_page*.png`. Exits nonzero on failure.

## Verification checklist (run every time, report results)

1. Output `MediaBox` == input on every page (scripts check this).
2. Render input and output at the same dpi (`pdftoppm -png -r 72`) and pixel-diff:
   every dark content pixel (L<100) must stay dark at the SAME coordinates
   outside intentionally edited regions (target: 100% retained, max diff 0).
3. clean_scan.py: ink-pixel count before == after, zero moved/lost.
4. Physical check to give the user: print at **Actual Size / 100%** (never
   "Fit"), then measure a labeled dimension with a ruler/calipers.
   measured ÷ expected = actual print scale; a uniform ~97% means the printer
   driver is scaling — disable "fit to printable area".

## Brand presets

**TABRIJA (default).** Logo bundled and pre-prepped. Palette gold `#B08D57`/
`#B89968`, deep brown `#1F1A16`, cream `#FAF6F0`. Known geometry for the Flex
Bangle Diameter Chart: US Letter 612×792 pt; embedded scan 1700×2200 px @ 200
dpi; clean vertical corridor x≈290–355 pt (center 322.5); content box rows
62–2137, cols 220–1687; calibration target 6 INCH oval = 52.81 × 44.01 mm.
Ring Sizer (make_ring_sizer.py): US Letter 612×792 pt; US 3–13 inner Ø
14.07–22.20 mm; 50 mm calibration bar at y = H−96; popular sizes {6, 6.5, 7, 10}.

**Any other store.** 1) Get their logo (PNG/SVG→PNG). 2) `prep_logo.py` once to
make it transparent. 3) Use `--logo their_transparent.png` on every
`overlay_logo.py` call. Everything else is identical — the true-to-size
guarantees don't depend on the brand.

## Dependencies
`pip install pypdf reportlab scipy pillow numpy pymupdf --break-system-packages`
plus poppler-utils (`pdfimages`, `pdftoppm`) — all preinstalled in Claude's
container. `make_ring_sizer.py` needs only reportlab; `verify_sizer.py` needs
pymupdf (a self-contained renderer, so poppler isn't required for sizers).

**Windows note:** `overlay_logo.py` writes temp files to a hardcoded `/tmp`,
which Python resolves to `C:\tmp` — create that folder once (`mkdir C:\tmp`)
before branding. If no Python is on PATH, install it (`winget install
Python.Python.3.12`) and call the full `python.exe` path.
