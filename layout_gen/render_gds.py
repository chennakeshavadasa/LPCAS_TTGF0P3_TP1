"""Render a GF180MCU GDS to PNG. usage: render_gds.py in.gds out.png [x0 y0 x1 y1] [title]"""
import os
import sys
import gdstk
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon

# (layer, datatype): (name, face, alpha, z)
STY = {
    (21, 0): ("Nwell", "#2ca02c", 0.10, 0),
    (22, 0): ("COMP", "#8fd18f", 0.55, 1),
    (31, 0): ("Nplus", None, 0, -1),
    (32, 0): ("Pplus", None, 0, -1),
    (30, 0): ("Poly", "#d62728", 0.55, 2),
    (33, 0): ("Cont", "#222222", 0.9, 3),
    (34, 0): ("M1", "#1f77b4", 0.35, 4),
    (35, 0): ("Via1", "#0b3c8c", 0.9, 5),
    (36, 0): ("M2", "#e377c2", 0.35, 6),
    (38, 0): ("Via2", "#7b1f5a", 0.9, 7),
    (42, 0): ("M3", "#ff7f0e", 0.30, 8),
    (40, 0): ("Via3", "#8c4a00", 0.9, 9),
    (46, 0): ("M4", "#9467bd", 0.18, 10),
}


def main():
    gds, out = sys.argv[1], sys.argv[2]
    win = [float(v) for v in sys.argv[3:7]] if len(sys.argv) >= 7 else None
    title = sys.argv[7] if len(sys.argv) >= 8 else gds.split("/")[-1]
    lib = gdstk.read_gds(gds)
    top = lib.top_level()[0]
    polys = top.get_polygons()
    if win is None:
        (x0, y0), (x1, y1) = top.bounding_box()
    else:
        x0, y0, x1, y1 = win
    w, h = x1 - x0, y1 - y0
    fig, ax = plt.subplots(figsize=(12, 12 * h / w + 0.6))
    for p in sorted(polys, key=lambda p: STY.get((p.layer, p.datatype), ("", None, 0, -1))[3]):
        s = STY.get((p.layer, p.datatype))
        if not s or s[1] is None:
            continue
        bx = p.bounding_box()
        if bx[1][0] < x0 or bx[0][0] > x1 or bx[1][1] < y0 or bx[0][1] > y1:
            continue
        ax.add_patch(Polygon(p.points, closed=True, fc=s[1], ec=s[1], alpha=s[2], lw=0.3))
    for lb in ([] if os.environ.get("NOLABELS") else top.get_labels()):
        if lb.layer in (34, 36, 42, 46) and x0 <= lb.origin[0] <= x1 and y0 <= lb.origin[1] <= y1:
            ax.text(lb.origin[0], lb.origin[1], lb.text, fontsize=7, color="black",
                    bbox=dict(fc="#ffff99", ec="none", alpha=0.8, pad=0.5))
    ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_aspect("equal")
    ax.set_xlabel("x (um)"); ax.set_ylabel("y (um)"); ax.set_title(title)
    handles = [plt.Rectangle((0, 0), 1, 1, fc=s[1], alpha=max(s[2], 0.4)) for k, s in STY.items() if s[1]]
    ax.legend(handles, [s[0] for s in STY.values() if s[1]], loc="upper left", bbox_to_anchor=(1.01, 1), fontsize=8)
    fig.savefig(out, dpi=170, bbox_inches="tight")


main()
