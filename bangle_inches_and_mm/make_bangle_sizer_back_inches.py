#!/usr/bin/env python3
"""
Inches-primary variant of make_bangle_sizer_back.py -- same page, same iron
rule (everything drawn in absolute points, 1 in = 72 pt exactly, so the
ruler is true to size), but the ruler and both tables lead with inches
instead of millimetres. Built for a mostly-US customer base.

Luxury acrylic handout, manufactured at a fixed size: no print-at-home
apparatus (no cut lines, no calibration bar). The ruler along the right
edge is a permanent, laser-etched-style feature.

Output: bangle_sizer_back_inches_raw.pdf  (US Letter, 612 x 792 pt)
Then brand with:  overlay_logo.py --mode watermark
"""
import os
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
LOGO_PATH = os.path.join(HERE, "..", ".claude", "skills",
                          "pdf-true-to-size-branding", "assets",
                          "Tabrija_Logo_Transparent.png")
_logo_im = Image.open(LOGO_PATH)
LOGO_AR = _logo_im.width / _logo_im.height

IN = 72.0                              # points per inch (exact)
MM = 72.0 / 25.4                       # points per millimetre (for mm secondary labels only)
W, H = letter                          # 612 x 792 pt -- the finished TRIM size (true-to-size)
BLEED = 0.125 * IN                     # 1/8 in print bleed on every side (9 pt)
PAGE_W, PAGE_H = W + 2 * BLEED, H + 2 * BLEED   # 630 x 810 pt bled sheet
# All drawing below uses trim coordinates (0..W, 0..H); page() translates the
# whole canvas by BLEED so the trim box sits centred inside the bled sheet.
# Nothing is scaled -- 1 in stays 72 pt, so the ruler is still true to size.

GOLD   = (0.690, 0.553, 0.341)         # #B08D57
GOLD2  = (0.722, 0.600, 0.408)         # #B89968
BROWN  = (0.122, 0.102, 0.086)         # #1F1A16
CREAM  = (0.980, 0.965, 0.941)         # #FAF6F0
GREY   = (0.45, 0.42, 0.39)
ZEBRA  = (0.972, 0.965, 0.957)

RULER_ZONE_W = 1.2 * IN                # keep main content clear of the right ruler column
LEFT, RIGHT = 34, W - RULER_ZONE_W     # content nudged left; wider ruler column gives the vertical
                                       # instruction text a safe margin off the right page edge
CONTENT_W = RIGHT - LEFT
CONTENT_CX = (LEFT + RIGHT) / 2        # re-centred axis: page minus the permanent ruler column

# hand circumference (inches) -> recommended flex bangle size
HAND_SIZE_ROWS = [
    ("≤ 5.98 in", "6\""),
    ("6.02 – 6.26 in", "6.25\""),
    ("6.30 – 6.50 in", "6.5\""),
    ("6.54 – 6.73 in", "6.75\""),
    ("6.77 – 7.01 in", "7\""),
    ("7.05 – 7.24 in", "7.25\""),
    ("7.28 – 7.48 in", "7.5\""),
    ("7.52 – 7.76 in", "7.75\""),
]

# size -> oval opening W x H (in) -> inner circumference (in / mm)
# same underlying dimensions as the front-page chart, re-expressed inches-first
SIZE_CONVERSION_ROWS = [
    ("6\"",    "2.08 × 1.73", "6.00 in / 152.4 mm"),
    ("6.25\"", "2.17 × 1.80", "6.25 in / 158.8 mm"),
    ("6.5\"",  "2.25 × 1.88", "6.50 in / 165.1 mm"),
    ("6.75\"", "2.34 × 1.95", "6.75 in / 171.5 mm"),
    ("7\"",    "2.43 × 2.02", "7.00 in / 177.8 mm"),
    ("7.25\"", "2.51 × 2.09", "7.25 in / 184.2 mm"),
    ("7.5\"",  "2.60 × 2.17", "7.50 in / 190.5 mm"),
    ("7.75\"", "2.69 × 2.24", "7.75 in / 196.9 mm"),
]


def header(c, title, subtitle):
    band_h = 76
    c.setFillColorRGB(*CREAM)
    # extend the band into the top and side bleed so the cut can't reveal a
    # white sliver above/beside it (it's the only edge-touching colour element)
    c.rect(-BLEED, H - band_h, W + 2 * BLEED, band_h + BLEED, stroke=0, fill=1)
    c.setStrokeColorRGB(*GOLD)
    c.setLineWidth(1.4)
    c.line(LEFT, H - band_h, RIGHT, H - band_h)
    c.setFillColorRGB(*BROWN)
    c.setFont("Times-Bold", 26)
    c.drawCentredString(CONTENT_CX, H - 38, title)
    c.setFillColorRGB(*GOLD)
    c.setFont("Times-Roman", 12.5)
    c.drawCentredString(CONTENT_CX, H - 58, subtitle)


def wrapped(c, x, y, text, font, size, leading, color, maxw):
    c.setFont(font, size)
    c.setFillColorRGB(*color)
    words, line = text.split(" "), ""
    for w in words:
        trial = (line + " " + w).strip()
        if c.stringWidth(trial, font, size) > maxw and line:
            c.drawString(x, y, line)
            y -= leading
            line = w
        else:
            line = trial
    if line:
        c.drawString(x, y, line)
        y -= leading
    return y


def table(c, x, top_y, width, headers, rows, col_x_fracs, row_h=17):
    n = len(rows)
    colx = [x + f * width for f in col_x_fracs]
    c.setFillColorRGB(*GOLD)
    c.rect(x, top_y - row_h, width, row_h, stroke=0, fill=1)
    c.setFillColorRGB(1, 1, 1)
    c.setFont("Helvetica-Bold", 9)
    for h_, cx in zip(headers, colx):
        c.drawString(cx, top_y - row_h + 5, h_)
    for i, row in enumerate(rows):
        ry = top_y - row_h * (i + 2)
        if i % 2 == 0:
            c.setFillColorRGB(*ZEBRA)
            c.rect(x, ry, width, row_h, stroke=0, fill=1)
        c.setFillColorRGB(*BROWN)
        c.setFont("Helvetica", 9.3)
        for val, cx in zip(row, colx):
            c.drawString(cx, ry + 5, val)
    c.setStrokeColorRGB(*GOLD2)
    c.setLineWidth(0.6)
    c.rect(x, top_y - row_h * (n + 1), width, row_h * (n + 1), stroke=1, fill=0)
    return top_y - row_h * (n + 1)


# ------------------------------------------------------------ right edge ruler
# Permanent feature (no cut-out, no calibration bar -- acrylic is manufactured
# at a fixed size). Spine runs top to bottom, ticks point inward (left).
RULER_R_SPINE_X = W - 0.62 * IN        # spine moved inward so the vertical text clears the edge
RULER_R_TOP_Y = H - 76 - 8             # y of the "0" mark, just below the header band
RULER_R_IN = 8.0                       # exact ruler length: 8 * 72 = 576 pt (verified)
RULER_R_BOTTOM_Y = RULER_R_TOP_Y - RULER_R_IN * IN
MEASURE_NOTE = ("Wrap a length of string or ribbon around the wrist. "
                 "Mark where it meets, then measure the string here.")


def ruler_right(c):
    def y_of(inch):
        return RULER_R_TOP_Y - inch * IN

    # continuous 0-8 in spine, exactly 576 pt (this is what
    # verify_bangle_sizer_inches.py measures)
    c.setStrokeColorRGB(*BROWN)
    c.setLineWidth(1.2)
    c.line(RULER_R_SPINE_X, y_of(0), RULER_R_SPINE_X, y_of(RULER_R_IN))

    # ticks every 1/8 in, extending inward (left) from the spine -- no 1/16ths
    for eighth in range(0, int(RULER_R_IN * 8) + 1):
        inch = eighth / 8.0
        y = y_of(inch)
        if eighth % 8 == 0:                            # every 1 in
            length, lw, color = 13, 1.1, BROWN
        elif eighth % 4 == 0:                          # every 1/2 in
            length, lw, color = 8, 0.8, BROWN
        else:                                          # every 1/8 in
            length, lw, color = 5, 0.5, GOLD2
        c.setStrokeColorRGB(*color)
        c.setLineWidth(lw)
        c.line(RULER_R_SPINE_X - length, y, RULER_R_SPINE_X, y)
        if eighth % 8 == 0 and inch > 0:
            c.setFillColorRGB(*BROWN)
            c.setFont("Times-Bold", 9)
            c.drawRightString(RULER_R_SPINE_X - length - 4, y - 3, str(int(inch)))

    # "in" unit label at the bottom of the ruler
    c.setFillColorRGB(*GREY)
    c.setFont("Helvetica-Oblique", 9)
    c.drawCentredString(RULER_R_SPINE_X - 9, y_of(RULER_R_IN) - 15, "in")

    # "0 START" marker and the measuring instruction, rotated vertically in
    # the outer margin strip between the spine and the page edge
    label_x = W - 0.42 * IN            # anchored ~0.38 in off the page edge (was hugging it)
    c.saveState()
    c.setFillColorRGB(*GOLD)
    c.setFont("Helvetica-Bold", 10)
    start_len = c.stringWidth("0 START", "Helvetica-Bold", 10)
    start_y0 = (RULER_R_TOP_Y - 6) - start_len
    c.translate(label_x, start_y0)
    c.rotate(90)
    c.drawString(0, 0, "0 START")
    c.restoreState()

    c.saveState()
    c.setFillColorRGB(*BROWN)
    c.setFont("Helvetica", 9)
    note_len = c.stringWidth(MEASURE_NOTE, "Helvetica", 9)
    note_y0 = (start_y0 - 14) - note_len
    c.translate(label_x, note_y0)
    c.rotate(90)
    c.drawString(0, 0, MEASURE_NOTE)
    c.restoreState()


# ---------------------------------------------------------------- main column
def instructions_block(c, top_y):
    c.setFillColorRGB(*BROWN)
    c.setFont("Helvetica-Bold", 12)
    c.drawString(LEFT, top_y, "How to measure your wrist")
    y = top_y - 15
    steps = [
        "Wrap a length of string or ribbon around the wrist.",
        "Mark where the string meets itself, then lay it flat against the ruler "
        "on the right edge of this card.",
        "Read the measurement in inches, then find your size in the table below.",
    ]
    for i, step in enumerate(steps, 1):
        c.setFillColorRGB(*GOLD)
        c.setFont("Helvetica-Bold", 10.5)
        c.drawString(LEFT, y, "%d." % i)
        y = wrapped(c, LEFT + 16, y, step, "Helvetica", 9.6, 12.5, BROWN, CONTENT_W - 16)
        y -= 4
    return y


def hand_size_table(c, top_y):
    c.setFillColorRGB(*BROWN)
    c.setFont("Helvetica-Bold", 11)
    c.drawString(LEFT, top_y, "Wrist circumference → recommended size")
    tbl_top = top_y - 14
    bottom = table(c, LEFT, tbl_top, CONTENT_W,
                    ["Wrist circumference", "Flex bangle size"],
                    HAND_SIZE_ROWS, [0.04, 0.62])
    y = wrapped(c, LEFT, bottom - 14,
                "Flex bangles gently expand to slide over your wrist. Between "
                "sizes? Choose the smaller size for a snug wrist fit, the "
                "larger for easy on/off.",
                "Helvetica-Oblique", 9, 11.5, GREY, CONTENT_W)
    return y


def size_conversion_table(c, top_y):
    c.setFillColorRGB(*BROWN)
    c.setFont("Helvetica-Bold", 11)
    c.drawString(LEFT, top_y, "Size conversion")
    tbl_top = top_y - 14
    bottom = table(c, LEFT, tbl_top, CONTENT_W,
                    ["Size", "Oval opening W × H (in)", "Inner circumference (in / mm)"],
                    SIZE_CONVERSION_ROWS, [0.04, 0.24, 0.55])
    return bottom


def footer(c):
    bh = 108                                # cream brand band height
    c.setFillColorRGB(*CREAM)               # band, extended into bleed on 3 sides
    c.rect(-BLEED, -BLEED, W + 2 * BLEED, bh + BLEED, stroke=0, fill=1)
    c.setStrokeColorRGB(*GOLD)
    c.setLineWidth(1.1)
    c.line(LEFT, bh, RIGHT, bh)

    logo_w = 128                            # logo, top-left of the band
    logo_h = logo_w / LOGO_AR
    c.drawImage(LOGO_PATH, LEFT, bh - 20 - logo_h,
                width=logo_w, height=logo_h, mask="auto")

    c.setFillColorRGB(*BROWN)               # social handle, below the logo
    c.setFont("Helvetica", 8.5)
    c.drawString(LEFT, 32, "@tabrijajewelry")
    c.setFillColorRGB(*GREY)
    c.setFont("Helvetica-Oblique", 7.5)
    c.drawString(LEFT, 21, "on Instagram & Facebook")

    c.setFillColorRGB(*BROWN)               # contact block, right-aligned
    c.setFont("Helvetica", 8)
    for i, t in enumerate([
        "tabrija.com   •   516-799-5131",
        "1-877-TABRIJA (822-7542)",
        "info@tabrija.com",
        "175 Great Neck Rd #302, Great Neck, NY 11021",
    ]):
        c.drawRightString(RIGHT, bh - 24 - i * 12.5, t)

    c.setFillColorRGB(*GREY)                # print-at-100% note, just above the band
    c.setFont("Helvetica-Oblique", 7.5)
    c.drawCentredString(CONTENT_CX, bh + 12,
                        "If printing at home, print at 100% / Actual Size — do not select "
                        "“fit to page.”")


def page(c):
    c.setTrimBox((BLEED, BLEED, BLEED + W, BLEED + H))   # 612 x 792 finished cut
    c.setBleedBox((0, 0, PAGE_W, PAGE_H))
    c.translate(BLEED, BLEED)                            # trim origin -> centred in the sheet
    header(c, "FLEX BANGLE SIZER", "Measure your wrist in inches")
    ruler_right(c)

    y = instructions_block(c, H - 76 - 20)
    y = hand_size_table(c, y - 14)
    size_conversion_table(c, y - 22)
    footer(c)


def main():
    out = "bangle_sizer_back_inches_raw.pdf"
    c = canvas.Canvas(out, pagesize=(PAGE_W, PAGE_H))
    c.setTitle("Tabrija Flex Bangle Sizer (Inches) - Back")
    c.setAuthor("Tabrija")
    page(c)
    c.showPage()
    c.save()
    print("WROTE %s  (sheet %.2f x %.2f in / %d x %d pt, trim %.2f x %.2f in, bleed %.3f in)"
          % (out, PAGE_W / 72, PAGE_H / 72, PAGE_W, PAGE_H, W / 72, H / 72, BLEED / 72))


if __name__ == "__main__":
    main()
