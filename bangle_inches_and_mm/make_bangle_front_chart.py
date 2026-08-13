#!/usr/bin/env python3
"""
True-to-size vector replacement for the crooked raster CAD screenshot of the
bangle oval chart. Same iron rule as the sibling sizer files: everything
drawn in absolute points, 1 in = 72 pt exactly, nothing scaled -- so each
oval measures its exact millimetre dimensions when printed, and every
dimension line/arrow is perfectly level (the whole point of the rewrite).

Output: bangle_front_chart_raw.pdf        (612 x 792 pt, no bleed)
        bangle_front_chart_raw_bleed.pdf  (630 x 810 pt, trim + bleed boxes)
Then brand with: overlay_logo.py --mode watermark
"""
from reportlab.pdfgen import canvas

IN = 72.0                              # points per inch (exact)
MM = 72.0 / 25.4                       # points per millimetre (exact)
W, H = 612, 792                        # US Letter trim size, points
BLEED = 0.125 * IN                     # 1/8 in bleed (9 pt)
PAGE_W, PAGE_H = W + 2 * BLEED, H + 2 * BLEED   # 630 x 810 bled sheet

BROWN = (0.122, 0.102, 0.086)          # #1F1A16

# (label, width_mm, height_mm) -- row-major, top-left to bottom-right
SIZES = [
    ("6 INCH",    52.81, 44.01),
    ("6.25 INCH", 55.01, 45.84),
    ("6.5 INCH",  57.21, 47.68),
    ("6.75 INCH", 59.41, 49.51),
    ("7 INCH",    61.61, 51.34),
    ("7.25 INCH", 63.81, 53.18),
    ("7.5 INCH",  66.01, 55.01),
    ("7.75 INCH", 68.21, 56.85),
]

COL_CX = [170, 442]                    # x centre of left, right column
ROW_CY = [668, 496, 318, 120]          # y centre of rows, top to bottom (spread so largest ovals clear labels)


def arrowhead(c, tip_x, tip_y, direction):
    """Thin OPEN (line) arrowhead at (tip_x, tip_y) pointing outward along
    direction ('up','down','left','right'): two slim barbs ~7 pt long angled
    back from the tip -- the classic CAD/engineering-drawing dimension arrow."""
    length, half = 7.0, 2.2
    if direction == "up":
        c.line(tip_x, tip_y, tip_x - half, tip_y - length)
        c.line(tip_x, tip_y, tip_x + half, tip_y - length)
    elif direction == "down":
        c.line(tip_x, tip_y, tip_x - half, tip_y + length)
        c.line(tip_x, tip_y, tip_x + half, tip_y + length)
    elif direction == "left":
        c.line(tip_x, tip_y, tip_x + length, tip_y - half)
        c.line(tip_x, tip_y, tip_x + length, tip_y + half)
    else:  # right
        c.line(tip_x, tip_y, tip_x - length, tip_y - half)
        c.line(tip_x, tip_y, tip_x - length, tip_y + half)


def oval_with_dims(c, cx, cy, label, width_mm, height_mm):
    w = width_mm * MM
    h = height_mm * MM
    left, right = cx - w / 2, cx + w / 2
    bottom, top = cy - h / 2, cy + h / 2

    # the oval itself -- exact millimetre size, no fill.
    # 0.6 pt stroke (~0.21 mm) keeps the printed ink tight around the exact
    # centreline so a customer aligning a bangle has minimal edge ambiguity.
    c.setStrokeAlpha(1)
    c.setStrokeColorRGB(*BROWN)
    c.setLineWidth(0.6)
    c.ellipse(left, bottom, right, top, stroke=1, fill=0)

    # Dimension callouts drawn thin + faded (0.3 pt @ 45% opacity) so they stay
    # subtle and let the true-size oval dominate. Reset to full opacity before
    # the centre label below.
    DIM_LW, DIM_ALPHA = 0.3, 0.45
    c.setLineWidth(DIM_LW)
    c.setStrokeAlpha(DIM_ALPHA)
    c.setFillAlpha(DIM_ALPHA)
    c.setFont("Helvetica", 8)

    OVER = 3.0       # extension lines overshoot slightly past the dimension line

    # ---- width dimension (above the oval) ----
    # Extension lines are TANGENT to the oval at its widest points (left/right
    # at mid-height cy) and run up past the dimension line -- grazing the
    # circumference the way the original drawing did, but perfectly vertical.
    y_dim = top + 14
    c.line(left, cy, left, y_dim + OVER)
    c.line(right, cy, right, y_dim + OVER)
    c.line(left, y_dim, right, y_dim)
    arrowhead(c, left, y_dim, "left")
    arrowhead(c, right, y_dim, "right")
    c.setFillColorRGB(*BROWN)
    c.drawCentredString(cx, y_dim + 4, "%.2f mm" % width_mm)

    # ---- height dimension (left of the oval) ----
    # Extension lines tangent at the top/bottom extreme points (cx, top/bottom),
    # running left past the dimension line -- perfectly horizontal.
    x_dim = left - 14
    c.line(cx, top, x_dim - OVER, top)
    c.line(cx, bottom, x_dim - OVER, bottom)
    c.line(x_dim, bottom, x_dim, top)
    arrowhead(c, x_dim, bottom, "down")
    arrowhead(c, x_dim, top, "up")
    c.saveState()
    c.translate(x_dim - 4, cy)
    c.rotate(90)
    c.setFillColorRGB(*BROWN)
    c.drawCentredString(0, 0, "%.2f mm" % height_mm)
    c.restoreState()

    # ---- centre label (back to full opacity) ----
    c.setStrokeAlpha(1)
    c.setFillAlpha(1)
    c.setFillColorRGB(*BROWN)
    c.setFont("Helvetica-Bold", 11)
    c.drawCentredString(cx, cy - 4, label)


def content(c):
    for i, (label, width_mm, height_mm) in enumerate(SIZES):
        row, col = divmod(i, 2)
        oval_with_dims(c, COL_CX[col], ROW_CY[row], label, width_mm, height_mm)


def main():
    # 1. plain trim-size PDF, no bleed
    out1 = "bangle_front_chart_raw.pdf"
    c = canvas.Canvas(out1, pagesize=(W, H))
    c.setTitle("Tabrija Flex Bangle Chart - Front")
    c.setAuthor("Tabrija")
    content(c)
    c.showPage()
    c.save()
    print("WROTE %s  (%d x %d pt)" % (out1, W, H))

    # 2. bled sheet: trim box centred inside bleed box, same content translated
    out2 = "bangle_front_chart_raw_bleed.pdf"
    c = canvas.Canvas(out2, pagesize=(PAGE_W, PAGE_H))
    c.setTitle("Tabrija Flex Bangle Chart - Front")
    c.setAuthor("Tabrija")
    c.setTrimBox((BLEED, BLEED, BLEED + W, BLEED + H))
    c.setBleedBox((0, 0, PAGE_W, PAGE_H))
    c.translate(BLEED, BLEED)
    content(c)
    c.showPage()
    c.save()
    print("WROTE %s  (%d x %d pt, trim %d x %d, bleed %.3f in)"
          % (out2, PAGE_W, PAGE_H, W, H, BLEED / IN))


if __name__ == "__main__":
    main()
