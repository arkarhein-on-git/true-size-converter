#!/usr/bin/env python3
"""
Generate a TRUE-TO-SIZE ring sizer PDF (US sizes 3-13) for Tabrija.

Iron rule (same spirit as pdf-true-to-size-branding): every measurable feature
is drawn in absolute points (1 pt = 1/72 in), so when printed at 100% / Actual
Size the circles equal the real ring inner diameters to the millimetre.

Output: ring_sizer_raw.pdf  (US Letter, 612 x 792 pt)
Then brand with:  overlay_logo.py --mode watermark
"""
import math
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter

# ---- exact unit conversion ----
MM = 72.0 / 25.4                      # points per millimetre
W, H = letter                          # 612 x 792 pt

# ---- brand palette ----
GOLD   = (0.690, 0.553, 0.341)         # #B08D57
GOLD2  = (0.722, 0.600, 0.408)         # #B89968
BROWN  = (0.122, 0.102, 0.086)         # #1F1A16
CREAM  = (0.980, 0.965, 0.941)         # #FAF6F0
TINT   = (0.962, 0.930, 0.866)         # light gold tint for popular rows
GREY   = (0.45, 0.42, 0.39)

# US ring size -> inner diameter (mm), industry standard table.
SIZES = [
    (3,   14.07), (3.5, 14.45), (4,   14.86), (4.5, 15.27), (5,   15.70),
    (5.5, 16.10), (6,   16.51), (6.5, 16.92), (7,   17.32), (7.5, 17.73),
    (8,   18.14), (8.5, 18.54), (9,   18.95), (9.5, 19.35), (10,  19.76),
    (10.5,20.17), (11,  20.57), (11.5,20.98), (12,  21.39), (12.5,21.79),
    (13,  22.20),
]
# Sizes most people buy (women avg US7 / 6.5 most common; men avg US10).
POPULAR = {6, 6.5, 7, 10}


def fmt_size(s):
    return str(int(s)) if float(s).is_integer() else str(s)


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
                        "CALIBRATION  —  this line must measure exactly 50 mm "
                        "(5 cm). If not, set your printer to Actual Size / 100%.")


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


# ---------------------------------------------------------------- page 1
def page_circles(c):
    header(c, "TABRIJA RING SIZER",
           "Print at 100% / Actual Size — never “Fit to page”")
    calibration_bar(c, H - 96)

    # method intro
    c.setFillColorRGB(*BROWN)
    c.setFont("Helvetica-Bold", 11)
    c.drawString(54, H - 124, "Method A — measure a ring you already own  (most accurate)")
    wrapped(c, 54, H - 140,
            "Slide a ring that fits over the circles until the inside of the band "
            "lines up with a circle’s edge. The number under that circle is your US size. "
            "Gold-ringed sizes are the most commonly purchased.",
            "Helvetica", 9.2, 11.5, GREY, W - 108)

    cols = 6
    cell_w = (W - 108) / cols
    grid_top = H - 196
    row_pitch = 130

    for idx, (size, dia) in enumerate(SIZES):
        r, ccol = divmod(idx, cols)
        cx = 54 + (ccol + 0.5) * cell_w
        row_top = grid_top - r * row_pitch
        cyc = row_top - 48
        rad = dia * MM / 2.0
        pop = size in POPULAR

        # circle (interior left clear so a real ring stays visible)
        c.setStrokeColorRGB(*GOLD)
        c.setLineWidth(1.6 if pop else 0.7)
        c.circle(cx, cyc, rad, stroke=1, fill=0)
        # center crosshair
        c.setLineWidth(0.5)
        c.setStrokeColorRGB(*GOLD2)
        c.line(cx - 3, cyc, cx + 3, cyc)
        c.line(cx, cyc - 3, cx, cyc + 3)
        if pop:
            c.setFillColorRGB(*GOLD)
            c.setFont("Helvetica-Bold", 6.5)
            c.drawCentredString(cx, cyc + rad + 4, "◆ POPULAR")

        lbl_y = row_top - 96
        c.setFillColorRGB(*BROWN)
        c.setFont("Helvetica-Bold", 12)
        c.drawCentredString(cx, lbl_y, "US " + fmt_size(size))
        c.setFillColorRGB(*GREY)
        c.setFont("Helvetica", 8.2)
        c.drawCentredString(cx, lbl_y - 11, "%.1f mm" % dia)

    c.setFillColorRGB(*GREY)
    c.setFont("Helvetica-Oblique", 8)
    c.drawCentredString(W / 2, 40,
                        "Measurements are inner diameter, US standard.  "
                        "For a perfect fit, measure at the end of the day when fingers are largest.")


# ---------------------------------------------------------------- page 2
def finger_ruler(c, top_y):
    """True-to-size mm ruler for the wrap-and-measure method."""
    c.setFillColorRGB(*BROWN)
    c.setFont("Helvetica-Bold", 11)
    c.drawString(54, top_y, "Method B — wrap & measure your finger")
    wrapped(c, 54, top_y - 15,
            "Wrap a strip of paper or a piece of string snugly around the base of your "
            "finger and mark where it overlaps. Lay it flat against the ruler below to read "
            "the circumference in millimetres, then find that value in the table for your US size.",
            "Helvetica", 9.2, 11.5, GREY, W - 108)

    length_mm = 75
    base_x = 70.0
    base_y = top_y - 64
    end_x = base_x + length_mm * MM

    # ruler baseline
    c.setStrokeColorRGB(*BROWN)
    c.setLineWidth(1.0)
    c.line(base_x, base_y, end_x, base_y)
    # ticks (up from baseline)
    for mmv in range(0, length_mm + 1):
        x = base_x + mmv * MM
        if mmv % 10 == 0:
            t = 11
            c.setLineWidth(1.0)
        elif mmv % 5 == 0:
            t = 7
            c.setLineWidth(0.8)
        else:
            t = 4
            c.setLineWidth(0.5)
        c.setStrokeColorRGB(*BROWN if mmv % 5 == 0 else GOLD2)
        c.line(x, base_y, x, base_y + t)
        if mmv % 10 == 0:
            c.setFillColorRGB(*BROWN)
            c.setFont("Helvetica-Bold", 8)
            c.drawCentredString(x, base_y + 14, str(mmv))
    c.setFillColorRGB(*GREY)
    c.setFont("Helvetica", 8)
    c.drawString(end_x + 6, base_y - 2, "mm")
    c.setFont("Helvetica-Oblique", 7.5)
    c.drawString(base_x, base_y - 13,
                 "True millimetre scale — 0–50 here must equal 5 cm. If not, print at 100% / Actual Size.")
    return base_y - 13


def conversion_table(c, top_y):
    c.setFillColorRGB(*BROWN)
    c.setFont("Helvetica-Bold", 11)
    c.drawString(54, top_y, "Full conversion table")

    half = (len(SIZES) + 1) // 2
    blocks = [SIZES[:half], SIZES[half:]]
    block_w = (W - 108 - 24) / 2
    headers = ["US", "Inner Ø (mm)", "Circumf. (mm)"]
    row_h = 17
    table_top = top_y - 14

    for b, rows in enumerate(blocks):
        bx = 54 + b * (block_w + 24)
        colx = [bx + 10, bx + block_w * 0.40, bx + block_w * 0.74]
        # header row
        c.setFillColorRGB(*GOLD)
        c.rect(bx, table_top - row_h, block_w, row_h, stroke=0, fill=1)
        c.setFillColorRGB(1, 1, 1)
        c.setFont("Helvetica-Bold", 8.5)
        for h_, x in zip(headers, colx):
            c.drawString(x, table_top - row_h + 4.5, h_)
        # data rows
        for i, (size, dia) in enumerate(rows):
            ry = table_top - row_h * (i + 2)
            pop = size in POPULAR
            if pop:
                c.setFillColorRGB(*TINT)
                c.rect(bx, ry, block_w, row_h, stroke=0, fill=1)
            elif i % 2 == 0:
                c.setFillColorRGB(0.972, 0.965, 0.957)
                c.rect(bx, ry, block_w, row_h, stroke=0, fill=1)
            c.setFillColorRGB(*BROWN)
            c.setFont("Helvetica-Bold" if pop else "Helvetica", 9)
            c.drawString(colx[0], ry + 4.5, fmt_size(size) + ("  ◆" if pop else ""))
            c.setFont("Helvetica", 9)
            c.drawString(colx[1], ry + 4.5, "%.2f" % dia)
            c.drawString(colx[2], ry + 4.5, "%.1f" % (dia * math.pi))
        # outline
        c.setStrokeColorRGB(*GOLD2)
        c.setLineWidth(0.6)
        c.rect(bx, table_top - row_h * (len(rows) + 1), block_w, row_h * (len(rows) + 1),
               stroke=1, fill=0)
    return table_top - row_h * (half + 1)


def popular_callout(c, y):
    bx, bw, bh = 54, W - 108, 42
    c.setFillColorRGB(*TINT)
    c.setStrokeColorRGB(*GOLD)
    c.setLineWidth(1.0)
    c.roundRect(bx, y - bh, bw, bh, 6, stroke=1, fill=1)
    c.setFillColorRGB(*BROWN)
    c.setFont("Helvetica-Bold", 10)
    c.drawString(bx + 14, y - 17, "◆  Most-purchased sizes")
    c.setFont("Helvetica", 9)
    c.setFillColorRGB(*GREY)
    c.drawString(bx + 14, y - 31,
                 "Women: average US 7 (US 6.5 most common, ≈16.9 mm).   "
                 "Men: average US 10 (≈19.8 mm).   Typical range US 5–11.")


def page_chart(c):
    header(c, "RING SIZE CHART", "Tabrija · US standard sizing")
    sy = finger_ruler(c, H - 104)
    tbl_bottom = conversion_table(c, sy - 30)
    popular_callout(c, tbl_bottom - 16)
    c.setFillColorRGB(*GREY)
    c.setFont("Helvetica-Oblique", 8)
    c.drawCentredString(W / 2, 40,
                        "Print at 100% / Actual Size (uncheck “fit to printable area”).  "
                        "tabrija.com")


def main():
    out = "ring_sizer_raw.pdf"
    c = canvas.Canvas(out, pagesize=letter)
    c.setTitle("Tabrija Ring Sizer")
    c.setAuthor("Tabrija")
    page_circles(c)
    c.showPage()
    page_chart(c)
    c.showPage()
    c.save()
    print("WROTE %s  (%.2f x %.2f in, %d x %d pt)"
          % (out, W / 72, H / 72, W, H))


if __name__ == "__main__":
    main()
