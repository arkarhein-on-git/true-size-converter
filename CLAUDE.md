# CLAUDE.md

Instructions for working in this repo. Read every session.

## What this is

Python generators that produce **true-to-size** print PDFs (ring & bangle sizers) for the
**TABRIJA** jewelry brand. Everything is drawn in absolute PDF points so it prints at exact
physical size. The critical guarantee: **a printed sizer must measure correct in the real world.**

## The one rule that matters

**Never break dimensional accuracy.** All geometry uses `1 pt = 1/72 in` and `MM = 72.0/25.4`.
Draw in absolute points, never scale content. PDFs must be printed at **100% / Actual Size**
(never "Fit to page"). If you touch a generator, the printed result must still measure true.

## Layout

- `ring/` — `make_ring_sizer.py` → `ring_sizer_raw.pdf`. US sizes 3–13, mm ruler, 50 mm calibration bar. Final: `Tabrija_Ring_Sizer.pdf`.
- `bangle_inches_and_mm/` — bangle "back" sheets:
  - `make_bangle_sizer_back.py` → `bangle_sizer_back_raw.pdf` (mm, print-at-home, cut strip + 50 mm calibration bar)
  - `make_bangle_sizer_back_inches.py` → `bangle_sizer_back_inches_raw.pdf` (inches, **bled 630×810 pt / trim 612×792**, acrylic handout — no cut lines/calibration)
- `bangle_acrylic/` — acrylic-variant output PDFs (`*_bleed.pdf` are print-ready).
- `.claude/skills/pdf-true-to-size-branding/` — reusable Skill: logo/watermark overlay + scan cleanup at exact scale. Use it (`overlay_logo.py`, `clean_scan.py`, `prep_logo.py`) instead of writing new branding code.

## How to run

Generators take no args: `python make_ring_sizer.py`, `python make_bangle_sizer_back.py`, `python make_bangle_sizer_back_inches.py`.

## Verify before done (required)

After changing any generator, run its matching verifier and confirm it passes (exits 0):

- `python ring/verify_ring_sizer.py [pdf]` — checks 612×792 pt page, 50 mm calibration bar at 300 DPI (±0.6 mm).
- `python bangle_inches_and_mm/verify_bangle_sizer.py [pdf]` — page size + 50 mm bar + 0–200 mm spine.
- `python bangle_inches_and_mm/verify_bangle_sizer_inches.py [pdf]` — 630×810 media / 612×792 trim + exact 576 pt (8 in) spine.

The inches verifier imports constants from its generator, so keep those names/values in sync.

## Working rules

- **Minimal / lazy.** Smallest change that works. Reuse the existing scripts and the Skill; add no new dependencies.
- **Ask before overwriting output PDFs** (`Tabrija_*.pdf`, `*_bleed.pdf`) — they may be final print assets.
- **Use cheap subagents** (Explore / Haiku) for bulk reading and searching.

## Dependencies

`reportlab` (generate), `PyMuPDF`/`fitz` (verify), plus `pypdf`, `Pillow`, `numpy`, `scipy` for the branding Skill.
