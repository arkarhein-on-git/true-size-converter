# True Size Converter

Generators for **true-to-size** printable jewelry sizers (rings & bangles) for the **TABRIJA** brand.
Every PDF is drawn in absolute PDF points, so when printed at **100% / Actual Size** it measures
correctly against a real ring or wrist. Print with "Fit to page" turned **off**.

## Requirements

```
pip install reportlab pymupdf pypdf pillow numpy scipy
```

`reportlab` generates the PDFs; `pymupdf` (fitz) renders them for verification.

## Ring sizer — `ring/`

```
python ring/make_ring_sizer.py          # -> ring_sizer_raw.pdf
python ring/verify_ring_sizer.py Tabrija_Ring_Sizer.pdf
```

US sizes 3–13 (inner Ø 14.07–22.20 mm), a wrap-and-measure mm ruler, a conversion table, and a
50 mm self-calibration bar. Final asset: `Tabrija_Ring_Sizer.pdf`.

## Bangle sizers — `bangle_inches_and_mm/`

Two "back" sheets (hand-circumference → bangle size, plus a size conversion table):

```
python bangle_inches_and_mm/make_bangle_sizer_back.py          # mm, print-at-home
python bangle_inches_and_mm/make_bangle_sizer_back_inches.py   # inches, acrylic handout (bled)
```

- **mm version** — cut-out ruler strip + 0–200 mm spine + 50 mm calibration bar. Verify:
  `python bangle_inches_and_mm/verify_bangle_sizer.py <pdf>`
- **inches version** — bled sheet (630×810 pt, trim 612×792 pt) with a permanent 0–8 in spine
  (exactly 576 pt); manufactured at fixed size, so no cut lines or calibration bar. Verify:
  `python bangle_inches_and_mm/verify_bangle_sizer_inches.py <pdf>`

## Acrylic variants — `bangle_acrylic/`

Print-ready acrylic bangle PDFs (`*_bleed.pdf` include bleed for production).

## Branding / cleanup Skill — `.claude/skills/pdf-true-to-size-branding/`

Reusable, brand-agnostic tools that add a logo/watermark or clean a scan **without changing page
size or scale** (true-to-size preserved):

- `prep_logo.py` — make a logo's background transparent.
- `overlay_logo.py` — watermark / center / place a logo onto a PDF; asserts the MediaBox is unchanged.
- `clean_scan.py` — whiten a scanned chart's background without moving ink pixels.
- `make_ring_sizer.py` / `verify_sizer.py` — bundled ring-sizer generator + verifier.

## The scale contract

`1 pt = 1/72 in`, `1 mm = 72/25.4 pt`. All features are drawn in absolute points. Verifiers render
at 300 DPI and measure the calibration bar / ruler spine to ±0.6 mm. If a change breaks a verifier,
the print is no longer true-to-size.

## Author

**Ar Kar Hein** — [github.com/arkarhein-on-git](https://github.com/arkarhein-on-git)

## How it was built

The scale contract, the verification requirements, and the print specs are mine, and every
generated asset had to pass its verifier before it went to production. These PDFs are the
sizers TABRIJA ships to customers. Development was AI-assisted (Claude Code).
