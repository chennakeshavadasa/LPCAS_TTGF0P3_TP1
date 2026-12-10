"""Metal artwork of the tile: lab, institute and author names in a 5 x 7 pixel font, an op-amp logo and a frame.

Every glyph is drawn on a pixel grid; runs of pixels in a row merge into one rectangle. Pixels that touch only
at a corner would be a DRC error (notch / spacing), so every such corner gets a bridge: a square of one pixel
centred on the corner, which overlaps both pixels by half a pixel. The rounded letters keep their shape and every
step of the outline stays at least half a pixel (0.5 um or more), above the 0.3 um metal4 width and spacing.
All shapes are floating metal.
shloka() places the Devanagari dedication to Lord Shiva from the Sri Rudram, a bitmap made by make_shloka.py.
"""

import os

FONT = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01111", "10000", "10000", "10000", "10000", "10000", "01111"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01111", "10000", "10000", "10111", "10001", "10001", "01111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "0": ["01110", "10011", "10101", "10101", "10101", "11001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00010", "00100", "01000", "11111"],
    "6": ["00110", "01000", "10000", "11110", "10001", "10001", "01110"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    ".": ["00000", "00000", "00000", "00000", "00000", "00000", "00100"],
    " ": ["00000"] * 7,
}

# op-amp symbol, 16 x 15 pixels: triangle, + and - inputs, output lead
OPAMP = [
    "0000100000000000",
    "0000110000000000",
    "0000101100000000",
    "1100100110000000",
    "0000100001100000",
    "0000100000110000",
    "0000100000001100",
    "0000100000000111",
    "0000100000001100",
    "0000100000110000",
    "0100100001100000",
    "1110100110000000",
    "0100101100000000",
    "0000110000000000",
    "0000100000000000",
]


def text_bitmap(s, gap=1):
    rows = [""] * 7
    for i, ch in enumerate(s.upper()):
        g = FONT[ch]
        for r in range(7):
            rows[r] += g[r] + ("0" * gap if i < len(s) - 1 else "")
    return rows


def diagonal_corners(bm):
    """(row, col) of the lower-right corner of every 2 x 2 cell whose pixels touch only diagonally"""
    out = []
    for r in range(len(bm) - 1):
        for c in range(len(bm[0]) - 1):
            a, b, d, e = bm[r][c], bm[r][c + 1], bm[r + 1][c], bm[r + 1][c + 1]
            if (a == e == "1" and b == d == "0") or (b == d == "1" and a == e == "0"):
                out.append((r + 1, c + 1))
    return out


def bitmap_rects(bm, x0, y0, p):
    """rectangles (nm) of a bitmap whose top-left pixel is at (x0, y0 top): one per horizontal run, plus the
    corner bridges"""
    out = []
    for r, row in enumerate(bm):
        c = 0
        while c < len(row):
            if row[c] == "1":
                c0 = c
                while c < len(row) and row[c] == "1":
                    c += 1
                out.append((x0 + c0 * p, y0 - (r + 1) * p, x0 + c * p, y0 - r * p))
            else:
                c += 1
    h = p // 2
    for r, c in diagonal_corners(bm):
        x, y = x0 + c * p, y0 - r * p
        out.append((x - h, y - h, x + h, y + h))
    return out


def artwork(x0, y0, x1, y1):
    """all rectangles (nm) of the artwork inside the box (x0, y0) .. (x1, y1)"""
    rects = []
    cx = (x0 + x1) // 2
    fw = 1200                                    # frame: double line, 1.2 um and 0.6 um
    for (a, b, c, d) in ((x0, y0, x1, y0 + fw), (x0, y1 - fw, x1, y1), (x0, y0, x0 + fw, y1), (x1 - fw, y0, x1, y1)):
        rects.append((a, b, c, d))
    i = 2400
    for (a, b, c, d) in ((x0 + i, y0 + i, x1 - i, y0 + i + 600), (x0 + i, y1 - i - 600, x1 - i, y1 - i),
                         (x0 + i, y0 + i, x0 + i + 600, y1 - i), (x1 - i - 600, y0 + i, x1 - i, y1 - i)):
        rects.append((a, b, c, d))

    def line(s, y_top, p, x_left=None):
        bm = text_bitmap(s)
        w = len(bm[0]) * p
        xl = cx - w // 2 if x_left is None else x_left
        rects.extend(bitmap_rects(bm, xl, y_top, p))
        return w, 7 * p

    y = y1 - 9000
    # title row: op-amp logo + LPCAS, centred together
    pl, pt = 2000, 4000
    logo = OPAMP
    wl = len(logo[0]) * pl
    wt = len(text_bitmap("LPCAS")[0]) * pt
    gap = 12000
    xl = cx - (wl + gap + wt) // 2
    rects.extend(bitmap_rects(logo, xl, y + 1000, pl))
    line("LPCAS", y, pt, xl + wl + gap)
    y -= 7 * pt + 8000
    line("IIT GANDHINAGAR", y, 2000)
    y -= 14000 + 7000
    rects.append((cx - 90000, y - 600, cx + 90000, y))   # rule
    y -= 7000
    for name in ("PRANAY ARVIND PATIL", "NITHIN PURUSHOTHAMA", "PROF. MADHAV PATHAK"):
        line(name, y, 1600)
        y -= 7 * 1600 + 5600
    y -= 1500
    line("FOLDED CASCODE OTA  GF180MCU  2026", y, 1000)
    return rects


SHLOKA_PITCH = 350                              # nm per pixel, as in make_shloka.py


def shloka(x0, y0, x1, y1):
    """rectangles (nm) of the Devanagari shloka (shloka.txt, from make_shloka.py) centred in the box"""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "shloka.txt")
    bm = [l.strip() for l in open(path) if l.strip() and not l.startswith("#")]
    p = SHLOKA_PITCH
    w, h = len(bm[0]) * p, len(bm) * p
    assert w <= x1 - x0 and h <= y1 - y0, "shloka does not fit its box"
    xl = (x0 + x1 - w) // 2 // 5 * 5
    yt = (y0 + y1 + h) // 2 // 5 * 5
    assert not diagonal_corners(bm), "shloka.txt has corner-only pixel contacts"
    return [r for r in bitmap_rects(bm, xl, yt, p)]


if __name__ == "__main__":                      # preview
    import sys
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    box = (56000, 166000, 322000, 318000)
    fig, ax = plt.subplots(figsize=(9, 5.2))
    for a, b, c, d in artwork(*box):
        ax.add_patch(Rectangle((a / 1000, b / 1000), (c - a) / 1000, (d - b) / 1000, color="#8e5bb5", lw=0))
    ax.set_xlim(box[0] / 1000 - 5, box[2] / 1000 + 5); ax.set_ylim(box[1] / 1000 - 5, box[3] / 1000 + 5)
    ax.set_aspect("equal"); fig.tight_layout(); fig.savefig(sys.argv[1] if len(sys.argv) > 1 else "art.png", dpi=150)
