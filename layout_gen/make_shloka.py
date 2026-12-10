"""Render the dedication to Lord Shiva from the Sri Rudram in Devanagari into a DRC-clean pixel bitmap.

    ॐ नमस्ते अस्तु भगवन् विश्वेश्वराय
    महादेवाय त्र्यम्बकाय त्रिपुरान्तकाय
    त्रिकाग्निकालाय कालाग्निरुद्राय
    नीलकण्ठाय मृत्युञ्जयाय सर्वेश्वराय
    सदाशिवाय श्रीमन्महादेवाय नमः ॥

The text is shaped with raqm (conjuncts such as श्व, त्र्य and ञ्ज) in FreeSerif Bold, thresholded, and cleaned so
that the metal4 drawn from it (pixel PITCH_NM) meets the gf180mcu rules:
  * pixels that touch only at a corner get one side pixel filled (no corner-to-corner contacts),
  * metal islands smaller than MIN_PIX pixels are removed (minimum area),
  * holes smaller than MIN_PIX pixels are filled (minimum enclosed area).
The result is stored in shloka.txt (one row of 0 / 1 per line), so the layout build needs no font.
Usage: python3 make_shloka.py [font.ttf]
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

LINES = ["ॐ नमस्ते अस्तु भगवन् विश्वेश्वराय", "महादेवाय त्र्यम्बकाय त्रिपुरान्तकाय",
         "त्रिकाग्निकालाय कालाग्निरुद्राय", "नीलकण्ठाय मृत्युञ्जयाय सर्वेश्वराय",
         "सदाशिवाय श्रीमन्महादेवाय नमः ॥"]
FONT = sys.argv[1] if len(sys.argv) > 1 else "/usr/share/fonts/truetype/freefont/FreeSerifBold.ttf"
SIZE = 40              # font size in pixels
LEAD = 1.30            # line pitch / font size
PITCH_NM = 350         # pixel size on silicon (metal4 width / space 280 nm)
MIN_PIX = 4


def render():
    font = ImageFont.truetype(FONT, SIZE, layout_engine=ImageFont.Layout.RAQM)
    boxes = [font.getbbox(l) for l in LINES]
    w = max(b[2] - b[0] for b in boxes) + 4
    pitch = round(SIZE * LEAD)
    h = pitch * (len(LINES) - 1) + max(b[3] for b in boxes) + 4
    im = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(im)
    for i, (l, b) in enumerate(zip(LINES, boxes)):
        lw = b[2] - b[0]
        d.text(((w - lw) // 2 - b[0], 2 + i * pitch), l, font=font, fill=255)   # centred lines
    a = np.array(im) >= 128
    ys, xs = np.nonzero(a)
    return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def components(mask):
    """4-connected components of a boolean mask: list of (size, touches_border, pixel list)"""
    h, w = mask.shape
    seen = np.zeros_like(mask)
    out = []
    for y0, x0 in zip(*np.nonzero(mask)):
        if seen[y0, x0]:
            continue
        stack, pix, border = [(y0, x0)], [], False
        seen[y0, x0] = True
        while stack:
            y, x = stack.pop()
            pix.append((y, x))
            border |= y in (0, h - 1) or x in (0, w - 1)
            for yy, xx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                if 0 <= yy < h and 0 <= xx < w and mask[yy, xx] and not seen[yy, xx]:
                    seen[yy, xx] = True
                    stack.append((yy, xx))
        out.append((len(pix), border, pix))
    return out


def clean(a):
    a = np.pad(a, 1)
    while True:
        changed = False
        # corner-only contacts: fill the upper-right / upper-left side pixel
        for y in range(a.shape[0] - 1):
            for x in range(a.shape[1] - 1):
                p, q, r, s = a[y, x], a[y, x + 1], a[y + 1, x], a[y + 1, x + 1]
                if p and s and not q and not r:
                    a[y, x + 1] = True; changed = True
                elif q and r and not p and not s:
                    a[y, x] = True; changed = True
        for n, _, pix in components(a):            # small metal islands
            if n < MIN_PIX:
                for y, x in pix:
                    a[y, x] = False
                changed = True
        for n, border, pix in components(~a):      # small holes
            if not border and n < MIN_PIX:
                for y, x in pix:
                    a[y, x] = True
                changed = True
        if not changed:
            break
    ys, xs = np.nonzero(a)
    return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


if __name__ == "__main__":
    bm = clean(render())
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "shloka.txt")
    with open(out, "w") as f:
        f.write(f"# Sri Rudram, dedication to Lord Shiva: {' / '.join(LINES)}\n")
        f.write(f"# pixel {PITCH_NM} nm, {bm.shape[1]} x {bm.shape[0]} pixels, "
                f"{bm.shape[1] * PITCH_NM / 1000:.1f} x {bm.shape[0] * PITCH_NM / 1000:.1f} um\n")
        for row in bm:
            f.write("".join("1" if v else "0" for v in row) + "\n")
    print(out, bm.shape, f"{bm.shape[1] * PITCH_NM / 1000:.1f} x {bm.shape[0] * PITCH_NM / 1000:.1f} um")
