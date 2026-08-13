#!/usr/bin/env python3
"""
Generate a TRUE-TO-SIZE "bangle sizer back page" for Tabrija -- printed on the
back of Flex_Bangle_Chart_CLEAN_Watermark.pdf.

Same iron rule as make_ring_sizer.py: every measurable feature is drawn in
absolute points (1 pt = 1/72 in), so at 100% / Actual Size the cut-out mm
ruler and the 50 mm calibration bar are true to the millimetre.

Output: bangle_sizer_back_raw.pdf  (US Letter, 612 x 792 pt)
Then brand with:  overlay_logo.py --mode watermark
"""
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter

# ---- exact unit conversion (same as make_ring_sizer.py) ----
MM = 72.0 / 25.4                      # points per millimetre
W, H = letter                          # 612 x 792 pt

# ---- brand palette (identical to make_ring_sizer.py) ----
GOLD   = (0.690, 0.553, 0.341)         # #B08D57
GOLD2  = (0.722, 0.600, 0.408)         # #B89968
BROWN  = (0.122, 0.102, 0.086)         # #1F1A16
CREAM  = (0.980, 0.965, 0.941)         # #FAF6F0
TINT   = (0.962, 0.930, 0.866)         # light gold tint
GREY   = (0.45, 0.42, 0.39)
ZEBRA  = (0.972, 0.965, 0.957)

LEFT, RIGHT = 54, W - 54
CONTENT_W = RIGHT - LEFT

# hand circumference (mm) -> recommended flex bangle size
HAND_SIZE_ROWS = [
    ("≤ 152 mm", "6\""),
    ("153 – 159 mm", "6.25\""),
    ("160 – 165 mm", "6.5\""),
    ("166 – 171 mm", "6.75\""),
    ("172 – 178 mm", "7\""),
    ("179 – 184 mm", "7.25\""),
    ("185 – 190 mm", "7.5\""),
    ("191 – 197 mm", "7.75\""),
]

# size -> oval opening W x H (mm) -> inner circumference (mm / in)
# (identical labeled dimensions used on the front-page chart -- do not change)
SIZE_CONVERSION_ROWS = [
    ("6\"",    "52.81 × 44.01", "152.4 mm / 6.00 in"),
    ("6.25\"", "55.01 × 45.84", "158.8 mm / 6.25 in"),
    ("6.5\"",  "57.21 × 47.68", "165.1 mm / 6.50 in"),
    ("6.75\"", "59.41 × 49.51", "171.5 mm / 6.75 in"),
    ("7\"",    "61.61 × 51.34", "177.8 mm / 7.00 in"),
    ("7.25\"", "63.81 × 53.18", "184.2 mm / 7.25 in"),
    ("7.5\"",  "66.01 × 55.01", "190.5 mm / 7.50 in"),
    ("7.75\"", "68.21 × 56.85", "196.9 mm / 7.75 in"),
]


def header(c, title, subtitle):
    band_h = 76
    c.setFillColorRGB(*CREAM)
    c.rect(0, H - band_h, W, band_h, stroke=0, fill=1)
    c.setStrokeColorRGB(*GOLD)
    c.setLineWidth(1.4)
    c.line(54, H - band_h, W - 54, H - band_h)
    c.setFillColorRGB(*BROWN)
    c.setFont("Times-Bold", 26)
    c.drawCentredString(W / 2, H - 38, title)
    c.setFillColorRGB(*GOLD)
    c.setFont("Times-Roman", 12.5)
    c.drawCentredString(W / 2, H - 58, subtitle)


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


def calibration_bar(c, cy):
    """A line exactly 50 mm long so the user can confirm 100% scale."""
    L = 50 * MM
    x0 = (W - L) / 2
    c.setStrokeColorRGB(*BROWN)
    c.setLineWidth(1.0)
    c.line(x0, cy, x0 + L, cy)
    for x in (x0, x0 + L):                      # end ticks
        c.line(x, cy - 5, x, cy + 5)
    for i in range(1, 50):                       # mm ticks
        x = x0 + i * MM
        t = 4 if i % 10 == 0 else (3 if i % 5 == 0 else 1.6)
        c.line(x, cy, x, cy + t)
    c.setFillColorRGB(*GREY)
    c.setFont("Helvetica", 8.5)
    c.drawCentredString(W / 2, cy + 9,
                        "This bar must measure exactly 50 mm — if not, disable "
                        "‘Fit to page’ and reprint at 100%.")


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


# ---------------------------------------------------------------- ruler strip
STRIP_W = 14 * MM                      # ~39.7 pt, cut-out mm ruler along left edge
SPINE_X = 6 * MM                       # baseline the mm ticks originate from
RULER_TOP_Y = H - 76 - 8               # y of the "0 mm" mark, just below header
RULER_MM_MAX = 240
SPINE_MM_MAX = 200                     # continuous "measurable" span (verified)

CALIBRATION_CY = 92                    # fixed y so verify_bangle_sizer.py can locate it


def ruler_strip(c):
    def y_of(mm):
        return RULER_TOP_Y - mm * MM

    # dashed full-height "cut here" guide at the strip's right edge
    c.setStrokeColorRGB(*BROWN)
    c.setLineWidth(0.8)
    c.setDash([3, 2])
    c.line(STRIP_W, 0, STRIP_W, H)
    c.setDash([])

    # continuous 0-200 mm spine (this is what verify_bangle_sizer.py measures)
    c.setStrokeColorRGB(*BROWN)
    c.setLineWidth(1.2)
    c.line(SPINE_X, y_of(0), SPINE_X, y_of(SPINE_MM_MAX))

    # tick marks, every 1 mm, for the full printed range 0-240 mm
    for mm in range(0, RULER_MM_MAX + 1):
        y = y_of(mm)
        if mm % 10 == 0:
            length, lw, color = 9, 1.0, BROWN
        elif mm % 5 == 0:
            length, lw, color = 5, 0.7, BROWN
        else:
            length, lw, color = 2.5, 0.4, GOLD2
        c.setStrokeColorRGB(*color)
        c.setLineWidth(lw)
        c.line(SPINE_X, y, SPINE_X + length, y)
        if mm % 10 == 0:
            c.setFillColorRGB(*BROWN)
            c.setFont("Helvetica-Bold", 6.5)
            c.drawRightString(STRIP_W - 3, y - 2.3, str(mm))

    # "0" start marker
    c.setFillColorRGB(*GOLD)
    c.setFont("Helvetica-Bold", 7.5)
    c.drawCentredString(SPINE_X - 8, RULER_TOP_Y + 10, "0")
    c.setFont("Helvetica", 6)
    c.drawCentredString(SPINE_X - 8, RULER_TOP_Y + 2, "start")

    # small vector scissors icon at the top of the dashed line
    sx, sy = STRIP_W, RULER_TOP_Y + 16
    c.setStrokeColorRGB(*BROWN)
    c.setLineWidth(0.9)
    c.line(sx - 5, sy - 5, sx + 5, sy + 5)
    c.line(sx - 5, sy + 5, sx + 5, sy - 5)
    c.setFillColorRGB(1, 1, 1)
    c.circle(sx - 5, sy - 5, 1.6, stroke=1, fill=1)
    c.circle(sx - 5, sy + 5, 1.6, stroke=1, fill=1)

    # rotated "cut along dashed line" note in the gutter
    c.saveState()
    c.setFillColorRGB(*GREY)
    c.setFont("Helvetica-Oblique", 7)
    c.translate(STRIP_W + 11, RULER_TOP_Y - 40)
    c.rotate(90)
    c.drawString(0, 0, "cut along dashed line →")
    c.restoreState()

    # "mm" unit label at the bottom of the ruler
    c.setFillColorRGB(*GREY)
    c.setFont("Helvetica-Oblique", 7)
    c.drawCentredString(STRIP_W / 2, y_of(RULER_MM_MAX) - 12, "mm")


# ---------------------------------------------------------------- main column
def instructions_block(c, top_y):
    c.setFillColorRGB(*BROWN)
    c.setFont("Helvetica-Bold", 12)
    c.drawString(LEFT, top_y, "How to measure your hand")
    y = top_y - 18
    steps = [
        "Cut out the ruler strip along the dashed line at the left edge of this page.",
        "Tuck your thumb against your palm and wrap the strip around the widest "
        "part of your hand, across the knuckles.",
        "Read the measurement in mm where the strip meets “0”, then find your "
        "size in the table below.",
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
    c.drawString(LEFT, top_y, "Hand circumference → recommended size")
    tbl_top = top_y - 14
    bottom = table(c, LEFT, tbl_top, CONTENT_W,
                    ["Hand circumference (at knuckles)", "Flex bangle size"],
                    HAND_SIZE_ROWS, [0.04, 0.62])
    y = wrapped(c, LEFT, bottom - 14,
                "Flex bangles gently expand to slide over your hand. Between "
                "sizes? Choose the smaller size for a snug wrist fit, the "
                "larger for easy on/off.",
                "Helvetica-Oblique", 8.3, 10.8, GREY, CONTENT_W)
    return y


def size_conversion_table(c, top_y):
    c.setFillColorRGB(*BROWN)
    c.setFont("Helvetica-Bold", 11)
    c.drawString(LEFT, top_y, "Size conversion")
    tbl_top = top_y - 14
    bottom = table(c, LEFT, tbl_top, CONTENT_W,
                    ["Size", "Oval opening W × H (mm)", "Inner circumference (mm / in)"],
                    SIZE_CONVERSION_ROWS, [0.04, 0.24, 0.55])
    return bottom


def page(c):
    header(c, "FLEX BANGLE SIZER", "Measure your hand — print at 100% / Actual Size")
    ruler_strip(c)

    y = instructions_block(c, H - 76 - 20)
    y = hand_size_table(c, y - 14)
    size_conversion_table(c, y - 22)
    calibration_bar(c, CALIBRATION_CY)

    c.setFillColorRGB(*GREY)
    c.setFont("Helvetica-Oblique", 8)
    c.drawCentredString(W / 2, 22,
                        "Print at 100% / Actual Size (uncheck “fit to printable area”).  "
                        "tabrija.com")


def main():
    out = "bangle_sizer_back_raw.pdf"
    c = canvas.Canvas(out, pagesize=letter)
    c.setTitle("Tabrija Flex Bangle Sizer - Back")
    c.setAuthor("Tabrija")
    page(c)
    c.showPage()
    c.save()
    print("WROTE %s  (%.2f x %.2f in, %d x %d pt)"
          % (out, W / 72, H / 72, W, H))


if __name__ == "__main__":
    main()
