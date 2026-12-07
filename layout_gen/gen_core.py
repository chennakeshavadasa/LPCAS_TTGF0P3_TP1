"""Generate the OTA core TTGF0P3_LPCAS_FC_OTA_core (gf180mcuD) for magic.

Floorplan: one vertical symmetry axis at x = 0; blocks stacked top to bottom in signal-flow order; every
guard ring has the same width, so the core is one compact rectangle.

  n-well, n+ ring (VAPWR)
    P1  PMOS bias       C | D M12 M15 M17 M18 D | C                 mirror pairs M12/M18, M15/M17
    P2  PMOS load       C | D A B B A A B D | C                     A = M8 (ip_lhs), B = M7 (ip_rhs)
                        C | D B A A B B A D | C                     2-D common centroid, 6 + 6
    P3  PMOS cascode    C | D A B B A D | C                         A = M6, B = M5
  p+ ring  N1  input pair    C | D A B B A D | C / C | D B A A B D | C    A = M16 (VINP), B = M11 (VINN)
  p+ ring  N2  NMOS cascode  C | D A B B A D | C                    A = M1, B = M2
  p+ ring  N3  VBIAS mirror  D T T M14 T T D / D T M3 M9 M4 T D / D T T X T T D
                             T = M10 tail (10), symmetric about both axes; X = inner dummy
  p+ ring  N4  NMOS bias     C | D M19 M20 M21 D | C

  D = dummy (gate, source, drain on the rail), C = long fill dummy at the row ends (all terminals on the rail,
  like D: no gate-oxide stress; they were VAPWR-VGND decaps before). Every unit, dummy and decap has the same orientation: vertical gate, source left, drain right,
  gate contact on top.

Routing: gates go up to m2 tracks above the row, S/D m1 stripes go down to m2 tracks below the row. Signal
m3 buses run vertically over the arrays as mirror pairs (lhs net at -x, rhs net at +x, shared nets at both).
Power m3 buses run over the ring sides (VGND, outer) and just inside them (VAPWR).
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from lay180 import (Layout, mos_unit, unit_width, tap_ring, sn, STRIPE, TRK_W, TRK_P, BUS_W, DIFF_GAP,
                    TAP_W, V1, SDW)

CELL = "tt_um_LPCAS_TTGF0P3_TP1_ota_core"
lay = Layout(CELL)

# name: (kind, W nm, L nm, S, G, D)
DEV = {
    "M8": ("p", 8000, 1000, "VAPWR", "vbp_diode", "ip_lhs_dr"),
    "M7": ("p", 8000, 1000, "VAPWR", "vbp_diode", "ip_rhs_dr"),
    "M6": ("p", 1500, 300, "ip_lhs_dr", "VBIASCP", "vbp_diode"),
    "M5": ("p", 1500, 300, "ip_rhs_dr", "VBIASCP", "vout"),
    "M15": ("p", 300, 300, "VAPWR", "VBIASCP", "net1"),
    "M12": ("p", 300, 300, "net1", "VBIASCP", "VBIASCP"),
    "M17": ("p", 300, 300, "VAPWR", "VBIASCP", "net2"),
    "M18": ("p", 300, 300, "net2", "VBIASCP", "VBIASCN"),
    "M16": ("n", 8500, 1000, "vs_diffpair", "vinp", "ip_lhs_dr"),
    "M11": ("n", 8500, 1000, "vs_diffpair", "vinn", "ip_rhs_dr"),
    "M1": ("n", 2000, 1000, "mn_bot_lhs_dr", "VBIASCN", "vbp_diode"),
    "M2": ("n", 2000, 1000, "mn_bot_rhs_dr", "VBIASCN", "vout"),
    "M10": ("n", 2000, 3000, "VGND", "vbias", "vs_diffpair"),
    "M3": ("n", 2000, 3000, "VGND", "vbias", "mn_bot_lhs_dr"),
    "M4": ("n", 2000, 3000, "VGND", "vbias", "mn_bot_rhs_dr"),
    "M9": ("n", 2000, 3000, "VGND", "vbias", "vbias"),
    "M14": ("n", 2000, 3000, "VGND", "vbias", "VBIASCP"),
    "M19": ("n", 1000, 1000, "VGND", "VBIASCN", "net3"),
    "M20": ("n", 1000, 1000, "net3", "VBIASCN", "net4"),
    "M21": ("n", 1000, 1000, "net4", "VBIASCN", "VBIASCN"),
}
RAIL = {"n": "VGND", "p": "VAPWR"}
DECAP_GATE = {"n": "VGND", "p": "VAPWR"}   # fill devices: gate on the rail too (Vgs = 0, no oxide stress)

# ------------------------------------------------------------------------------------------- buses
BUS_PAIRS = [   # (left, right), innermost first
    ("vs_diffpair", "vs_diffpair"),
    ("ip_lhs_dr", "ip_rhs_dr"),
    ("vinp", "vinn"),
    ("vbp_diode", "vout"),
    ("mn_bot_lhs_dr", "mn_bot_rhs_dr"),
    ("vbias", "vbias"),
    ("VBIASCP", "VBIASCP"),
    ("VBIASCN", "VBIASCN"),
]
BUS_PITCH = 700
X_BUS0 = 1400
PWR_W = 1200
LOCAL = ("net1", "net2", "net3", "net4")

ROWS = [
    # block, units, top tracks (gates), bottom tracks (S/D)
    ("P", ["D", "M12", "M15", "M17", "M18", "D"], ["VBIASCP"], ["net1", "net2", "VBIASCP", "VBIASCN"]),
    ("P", ["D", "M8", "M7", "M7", "M8", "M8", "M7", "D"], ["vbp_diode"], ["ip_lhs_dr", "ip_rhs_dr"]),
    ("P", ["D", "M7", "M8", "M8", "M7", "M7", "M8", "D"], ["vbp_diode"], ["ip_lhs_dr", "ip_rhs_dr"]),
    ("P", ["D", "M6", "M5", "M5", "M6", "D"], ["VBIASCP"], ["ip_lhs_dr", "ip_rhs_dr", "vbp_diode", "vout"]),
    ("N1", ["D", "M16", "M11", "M11", "M16", "D"], ["vinp", "vinn"], ["ip_lhs_dr", "ip_rhs_dr", "vs_diffpair"]),
    ("N1", ["D", "M11", "M16", "M16", "M11", "D"], ["vinp", "vinn"], ["ip_lhs_dr", "ip_rhs_dr", "vs_diffpair"]),
    ("N2", ["D", "M1", "M2", "M2", "M1", "D"], ["VBIASCN"], ["vbp_diode", "vout", "mn_bot_lhs_dr", "mn_bot_rhs_dr"]),
    ("N3", ["D", "M10", "M10", "M14", "M10", "M10", "D"], ["vbias"], ["vs_diffpair", "VBIASCP"]),
    ("N3", ["D", "M10", "M3", "M9", "M4", "M10", "D"], ["vbias"], ["vs_diffpair", "mn_bot_lhs_dr", "vbias", "mn_bot_rhs_dr"]),
    ("N3", ["D", "M10", "M10", "X", "M10", "M10", "D"], ["vbias"], ["vs_diffpair"]),
    ("N4", ["D", "M19", "M20", "M21", "D"], ["VBIASCN"], ["net3", "net4", "VBIASCN"]),
]

ROW_GAP = 450      # outer track edge of one row to the outer track edge of the next row
RING_GAP = 600     # track / diffusion edge to the inner edge of a ring
BLOCK_GAP = 1100   # ring to ring
DEC_MIN = 1500     # do not draw a decap shorter than this (L)


def bus_x(net):
    xs = []
    for k, (l, r) in enumerate(BUS_PAIRS):
        x = X_BUS0 + k * BUS_PITCH
        if l == net:
            xs.append(-x)
        if r == net:
            xs.append(x)
    return xs


def row_width(units, W, L):
    uw = unit_width(L, W)
    return len(units) * uw + (len(units) - 1) * DIFF_GAP


# core inner width: the widest row
def dims(units):
    real = [u for u in units if u not in ("D", "X")]
    return DEV[real[0]][0], DEV[real[0]][1], DEV[real[0]][2]


INNER = max(row_width(u, *dims(u)[1:]) for _, u, _, _ in ROWS)
INNER_HALF = (INNER + 1) // 2
RING_HALF = INNER_HALF + RING_GAP + TAP_W
X_VGND = RING_HALF - TAP_W // 2                    # over the ring side
X_VAPWR = X_VGND - PWR_W - 400                     # just inside the ring

track_log = []
row_log = []
decap_log = []


def place_row(blk, units, top_nets, bot_nets, ytop_band):
    kind, W, L = dims(units)
    rail = RAIL[kind]
    uw = unit_width(L, W)
    pitch = uw + DIFF_GAP
    rw = row_width(units, W, L)
    x0 = -rw // 2
    # decaps: fill to the core width on both sides (same W, same orientation)
    free = INNER_HALF - rw // 2 - DIFF_GAP
    Ld = free - 2 * (SDW + (20 if W < 360 else 0))
    Ld = (Ld // 10) * 10
    has_dec = Ld >= DEC_MIN
    tops = list(top_nets) + [rail] + ([DECAP_GATE[kind]] if has_dec and DECAP_GATE[kind] != rail else [])
    bots = list(bot_nets) + [rail]
    nt = len(tops)
    yd = ytop_band - (1050 + (nt - 1) * TRK_P + TRK_W // 2) - W
    top = yd + W
    ytop = {n: top + 1050 + i * TRK_P for i, n in enumerate(tops)}
    ybot = {n: yd - 600 - i * TRK_P for i, n in enumerate(bots)}
    xs = {}

    def unit(xl, Lu, s, g, d, tag):
        u = mos_unit(lay, kind, xl, yd, W, Lu)
        yt = ytop[g]
        lay.vwire("metal1", u["g_x"], u["pad_top"] - 100, yt + V1 // 2 + 60, STRIPE)
        lay.via1(u["g_x"], yt)
        xs.setdefault(g, []).append(u["g_x"])
        for net, x in ((s, u["s_x"]), (d, u["d_x"])):
            yb = ybot[net]
            lay.vwire("metal1", x, u["cy1"], yb - V1 // 2 - 60, STRIPE)
            lay.via1(x, yb)
            xs.setdefault(net, []).append(x)
        return (tag, u["xl"], u["xr"])

    placed = []
    for k, name in enumerate(units):
        xl = x0 + k * pitch
        if name in ("D", "X"):
            placed.append(unit(xl, L, rail, rail, rail, name))
        else:
            _, _, _, s, g, d = DEV[name]
            placed.append(unit(xl, L, s, g, d, name))
    if has_dec:
        dg = DECAP_GATE[kind]
        wdec = 2 * (SDW + (20 if W < 360 else 0)) + Ld
        placed.insert(0, unit(x0 - DIFF_GAP - wdec, Ld, rail, dg, rail, "C"))
        placed.append(unit(x0 + rw + DIFF_GAP, Ld, rail, dg, rail, "C"))
        decap_log.append(dict(kind=kind, W=W, L=Ld, n=2))
    row_log.append(dict(block=blk, kind=kind, units=units, W=W, L=L, yd=yd, placed=placed,
                        dummies=sum(1 for u in units if u in ("D", "X"))))
    for n, y in list(ytop.items()) + list(ybot.items()):
        track_log.append([n, y, min(xs[n]), max(xs[n]), kind])
    return min(ybot.values()) - TRK_W // 2


# ------------------------------------------------------------------------------------------- stack rows
y = 0
blocks = {}
prev = None
for blk, units, top, bot in ROWS:
    if prev is not None:
        y -= (2 * (RING_GAP + TAP_W) + BLOCK_GAP) if blk != prev else ROW_GAP
    hi = y
    lo = place_row(blk, units, top, bot, y)
    b = blocks.setdefault(blk, dict(lo=lo, hi=hi, kind=dims(units)[0]))
    b["lo"] = min(b["lo"], lo)
    y = lo
    prev = blk

rings = {}
for blk, b in blocks.items():
    y1, y2 = b["lo"] - RING_GAP - TAP_W, b["hi"] + RING_GAP + TAP_W
    tap_ring(lay, "n" if b["kind"] == "p" else "p", -RING_HALF, y1, RING_HALF, y2)
    rings[blk] = (y1, y2, b["kind"])
# one n-well over the whole PMOS block (n-ring included)
py1, py2, _ = rings["P"]
lay.rect("nwell", -RING_HALF - 420, py1 - 420, RING_HALF + 420, py2 + 420)

# ------------------------------------------------------------------------------------------- tracks
PWR_X = {"VGND": [-X_VGND, X_VGND], "VAPWR": [-X_VAPWR, X_VAPWR]}
for net, yt, xa, xb, kind in track_log:
    if net in LOCAL:
        lay.hwire("metal2", xa - 200, xb + 200, yt, TRK_W)
        lay.label(net, "metal2", xa, yt - 100, xa + 200, yt + 100)
        continue
    if net in PWR_X:
        ring_net = RAIL[kind]
        xe = RING_HALF - TAP_W // 2 if net == ring_net else X_VAPWR if net == "VAPWR" else X_VGND
        lay.hwire("metal2", -xe - 200, xe + 200, yt, TRK_W)
        for s in (-1, 1):
            if net == ring_net:
                lay.via1(s * (RING_HALF - TAP_W // 2), yt)
            lay.via2(s * (X_VGND if net == "VGND" else X_VAPWR), yt)
        lay.label(net, "metal2", xa, yt - 100, xa + 200, yt + 100)
        continue
    bx = bus_x(net)
    lay.hwire("metal2", min([xa] + bx) - 200, max([xb] + bx) + 200, yt, TRK_W)
    for x in bx:
        lay.via2(x, yt)
    lay.label(net, "metal2", xa, yt - 100, xa + 200, yt + 100)

# ------------------------------------------------------------------------------------------- buses
ytop_all = max(r[1] for r in rings.values())
ybot_all = min(r[0] for r in rings.values())
EXIT_BOTTOM = ybot_all - 1500
POWER_TOP = ytop_all + 1500
PORTS = ["vinp", "vinn", "vbias", "vout", "VAPWR", "VGND"]
span = {}
for net, yt, *_ in track_log:
    if net in LOCAL:
        continue
    lo, hi = span.get(net, (yt, yt))
    span[net] = (min(lo, yt), max(hi, yt))
ported = set()
for net, (lo, hi) in span.items():
    xs = PWR_X.get(net, bus_x(net))
    w = PWR_W if net in PWR_X else BUS_W
    y1 = EXIT_BOTTOM if net in ("vinp", "vinn", "vout", "vbias") else lo - 200
    y2 = POWER_TOP if net in PWR_X else hi + 200
    if net in PWR_X:
        y1 = ybot_all
    for x in xs:
        lay.vwire("metal3", x, y1, y2, w)
        port = None
        if net in PORTS and net not in ported:
            port = PORTS.index(net) + 1
            ported.add(net)
        yl = y1 + 100 if net in ("vinp", "vinn", "vout", "vbias") else y2 - 300
        lay.label(net, "metal3", x - 100, yl, x + 100, yl + 200, port)

# p-rings: extra m1 -> m3 stacks along the ring sides tie them to the VGND buses
for blk, (y1, y2, kind) in rings.items():
    if kind == "p":       # PMOS block: n+ ring is VAPWR, no VGND stacks
        continue
    for s in (-1, 1):
        for yy in (y1 + TAP_W // 2, y2 - TAP_W // 2):
            lay.via1(s * (RING_HALF - TAP_W // 2), yy, iso=True)
            lay.via2(s * (RING_HALF - TAP_W // 2), yy, iso=True)

bb = lay.bbox()
meta = dict(cell=CELL, bbox_nm=bb, ring_half=RING_HALF, rings=rings,
            bus={n: bus_x(n) for p in BUS_PAIRS for n in p}, power_x=PWR_X,
            exit_bottom=EXIT_BOTTOM, power_top=POWER_TOP, rows=row_log, decaps=decap_log)
out = sys.argv[1] if len(sys.argv) > 1 else "build"
os.makedirs(out, exist_ok=True)
open(os.path.join(out, CELL + ".tcl"), "w").write(lay.tcl())
json.dump(meta, open(os.path.join(out, CELL + ".json"), "w"), indent=1)
print("bbox um", [v / 1000 for v in bb], "size", (bb[2] - bb[0]) / 1000, "x", (bb[3] - bb[1]) / 1000)
