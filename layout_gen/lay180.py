"""Small programmatic layout library for magic / gf180mcuD (3.3 V devices).

All coordinates are integer nanometres on a 5 nm grid. Shapes are collected per magic layer and emitted as
a Tcl script (box / paint / label) in a fixed layer order so that magic builds the devices (diff + poly ->
nmos / pmos) and the contacts.

Every transistor is drawn as one single-gate unit with its own source and drain diffusion: a device of
multiplier m is m identical units (multipliers, not fingers), so each unit is exactly the model device.
"""
import collections

GRID = 5


def sn(v):
    return int(round(v / GRID)) * GRID


ORDER = ["nwell", "ndiff", "pdiff", "psubdiff", "nsubdiff", "poly",
         "nmos", "pmos", "ndiffc", "pdiffc", "psubdiffcont", "nsubdiffcont", "polycontact",
         "metal1", "via1", "metal2", "via2", "metal3", "via3", "metal4"]

# ---- rule-derived constants (nm), gf180mcuD magic tech -----------------------------------------
CT = 230            # drawn contact (ndc/pdc/pc/psc/nsc)
DS = 65             # diffusion / poly / tap surround of contact
GC = 145            # contact edge to gate edge (gate_to_diffcont 0.26 centre)
SDW = DS + CT + GC  # 440: S/D diffusion beyond the gate
ENDCAP = 220        # poly overhang beyond diffusion
PC_Y0 = 300         # diff top -> poly contact bottom (keeps gate m1 pad 255 nm from the S/D stripes)
HEADMIN = CT + 2 * DS  # 360: minimum poly head
M1S = 55            # m1 surround of contacts
STRIPE = CT + 2 * M1S  # 340: S/D m1 stripe width
V1 = 260            # via1 drawn
V2 = 280            # via2 drawn
V3 = 280            # via3 drawn
TRK_W = 340         # m2 track width
TRK_P = 660         # m2 track pitch
BUS_W = 400         # m3 bus width
DIFF_GAP = 340      # unit-to-unit diffusion gap
TAP_W = 420         # guard-ring tap width


class Layout:
    def __init__(self, name):
        self.name = name
        self.shapes = collections.defaultdict(list)
        self.labels = []    # (net, layer, x1, y1, x2, y2, port)

    def rect(self, layer, x1, y1, x2, y2):
        x1, x2 = sorted((sn(x1), sn(x2)))
        y1, y2 = sorted((sn(y1), sn(y2)))
        if x1 == x2 or y1 == y2:
            raise ValueError(f"zero-size {layer} {x1} {y1} {x2} {y2}")
        self.shapes[layer].append((x1, y1, x2, y2))
        return (x1, y1, x2, y2)

    def label(self, net, layer, x1, y1, x2, y2, port=None):
        self.labels.append((net, layer, sn(x1), sn(y1), sn(x2), sn(y2), port))

    # ------------------------------------------------------------------ vias
    # Directional pads: lower metal of via1 / via2 / via3 runs vertically (S/D stripes, gate risers,
    # ring sides, m3 buses), the upper metal of via1 / via3 runs horizontally (m2 tracks, m4 jogs).
    # iso=True gives square pads that meet the minimum area on their own (via stacks).
    def via1(self, cx, cy, iso=False):
        h = V1 // 2
        self.rect("via1", cx - h, cy - h, cx + h, cy + h)
        e1, e2 = (70, 70) if iso else (40, 60)
        self.rect("metal1", cx - h - e1, cy - h - e2, cx + h + e1, cy + h + e2)
        self.rect("metal2", cx - h - e2, cy - h - e1, cx + h + e2, cy + h + e1)

    def via2(self, cx, cy, iso=False):
        h = V2 // 2
        self.rect("via2", cx - h, cy - h, cx + h, cy + h)
        e1, e2 = (60, 60) if iso else (30, 50)
        self.rect("metal2", cx - h - e2, cy - h - e1, cx + h + e2, cy + h + e1)
        self.rect("metal3", cx - h - e1, cy - h - e2, cx + h + e1, cy + h + e2)

    def via3(self, cx, cy):
        h = V3 // 2
        self.rect("via3", cx - h, cy - h, cx + h, cy + h)
        self.rect("metal3", cx - h - 60, cy - h - 60, cx + h + 60, cy + h + 60)
        self.rect("metal4", cx - h - 60, cy - h - 60, cx + h + 60, cy + h + 60)

    def via_array(self, kind, x1, y1, x2, y2, pitch=700):
        """fill a rectangle with vias of one kind (power straps)"""
        f = {"via1": self.via1, "via2": self.via2, "via3": self.via3}[kind]
        nx = max(1, (x2 - x1 - 400) // pitch + 1)
        ny = max(1, (y2 - y1 - 400) // pitch + 1)
        ox = (x1 + x2 - (nx - 1) * pitch) // 2
        oy = (y1 + y2 - (ny - 1) * pitch) // 2
        for i in range(nx):
            for j in range(ny):
                f(sn(ox + i * pitch), sn(oy + j * pitch))

    # ------------------------------------------------------------------ wires
    def hwire(self, layer, x1, x2, y, w):
        return self.rect(layer, min(x1, x2), y - w // 2, max(x1, x2), y + w // 2)

    def vwire(self, layer, x, y1, y2, w):
        return self.rect(layer, x - w // 2, min(y1, y2), x + w // 2, max(y1, y2))

    # ------------------------------------------------------------------ output
    def tcl(self):
        out = [f"load {self.name} -force", "snap internal", "box 0 0 0 0"]
        unknown = set(self.shapes) - set(ORDER)
        if unknown:
            raise ValueError(f"layers not in ORDER: {unknown}")
        for layer in ORDER:
            for (x1, y1, x2, y2) in self.shapes.get(layer, []):
                out.append(f"box {x1/1000:.3f}um {y1/1000:.3f}um {x2/1000:.3f}um {y2/1000:.3f}um")
                out.append(f"paint {layer}")
        for (net, layer, x1, y1, x2, y2, port) in self.labels:
            out.append(f"box {x1/1000:.3f}um {y1/1000:.3f}um {x2/1000:.3f}um {y2/1000:.3f}um")
            out.append(f"label {net} FreeSans 0.3 0 0 0 c {layer}")
            if port is not None:
                out.append(f"port make {port}")
                out.append("port use " + ("ground" if net == "VGND" else "power" if net == "VAPWR" else "signal"))
                out.append("port class inout")
        return "\n".join(out) + "\n"

    def bbox(self, layers=None):
        xs, ys = [], []
        for layer, rs in self.shapes.items():
            if layers and layer not in layers:
                continue
            for r in rs:
                xs += [r[0], r[2]]
                ys += [r[1], r[3]]
        return min(xs), min(ys), max(xs), max(ys)


# ======================================================================================================
#  one MOS unit (single gate, own S and D)
# ======================================================================================================
def mos_unit(lay, kind, xl, yd, W, L):
    """Draw one unit with its diffusion starting at x = xl, channel from yd to yd + W.

    Returns dict with s_x, d_x (contact-column centres), g_x (gate centre), the contact y-range,
    and the gate m1 pad top.
    """
    diff = "ndiff" if kind == "n" else "pdiff"
    dc = "ndiffc" if kind == "n" else "pdiffc"
    narrow = W < CT + 2 * DS
    gc = GC + 20 if narrow else GC          # dog-bone pads keep 100 nm from the endcap poly
    sdw = DS + CT + gc
    xg0, xg1 = xl + sdw, xl + sdw + L
    xr = xg1 + sdw
    # contact columns
    s_x = xl + DS + CT // 2
    d_x = xg1 + gc + CT // 2
    if not narrow:
        lay.rect(diff, xl, yd, xr, yd + W)
        cy0, cy1 = yd + DS, yd + W - DS
    else:   # narrow device: dog-bone S/D pads, channel keeps width W
        pad = CT + 2 * DS
        py0 = yd + W // 2 - pad // 2
        lay.rect(diff, xl, yd, xr, yd + W)
        lay.rect(diff, xl, py0, xg0 - 100, py0 + pad)
        lay.rect(diff, xg1 + 100, py0, xr, py0 + pad)
        cy0, cy1 = py0 + DS, py0 + pad - DS
    lay.rect(dc, s_x - CT // 2, cy0, s_x + CT // 2, cy1)
    lay.rect(dc, d_x - CT // 2, cy0, d_x + CT // 2, cy1)
    # S/D m1 stripes (extended later down to the tracks)
    lay.rect("metal1", s_x - STRIPE // 2, cy0 - M1S, s_x + STRIPE // 2, cy1 + M1S)
    lay.rect("metal1", d_x - STRIPE // 2, cy0 - M1S, d_x + STRIPE // 2, cy1 + M1S)
    # gate poly with a contacted head on top
    gx = (xg0 + xg1) // 2
    top = yd + W
    hw = max(L, HEADMIN)
    lay.rect("poly", xg0, yd - ENDCAP, xg1, top + PC_Y0 - DS)
    lay.rect("poly", gx - hw // 2, top + PC_Y0 - DS, gx + hw // 2, top + PC_Y0 + CT + DS)
    lay.rect("polycontact", gx - hw // 2 + DS, top + PC_Y0, gx + hw // 2 - DS, top + PC_Y0 + CT)
    pad_top = top + PC_Y0 + CT + M1S
    lay.rect("metal1", gx - hw // 2 + DS - M1S, top + PC_Y0 - M1S, gx + hw // 2 - DS + M1S, pad_top)
    return dict(s_x=s_x, d_x=d_x, g_x=gx, cy0=cy0, cy1=cy1, pad_top=pad_top, xl=xl, xr=xr,
                yb=yd, yt=yd + W)


def unit_width(L, W=10000):
    return 2 * (SDW + (20 if W < CT + 2 * DS else 0)) + L


# ======================================================================================================
#  guard rings
# ======================================================================================================
def tap_ring(lay, kind, x1, y1, x2, y2, w=TAP_W):
    """closed tap ring; (x1,y1)-(x2,y2) is the OUTER edge. kind 'p' = psubdiff, 'n' = nsubdiff."""
    tap = "psubdiff" if kind == "p" else "nsubdiff"
    tc = "psubdiffcont" if kind == "p" else "nsubdiffcont"
    for (a, b, c, d) in ((x1, y1, x2, y1 + w), (x1, y2 - w, x2, y2), (x1, y1, x1 + w, y2), (x2 - w, y1, x2, y2)):
        lay.rect(tap, a, b, c, d)
    i = (w - CT) // 2
    # contact strips: horizontal sides full length, vertical sides in between (one L-free set of bars)
    lay.rect(tc, x1 + i, y1 + i, x2 - i, y1 + i + CT)
    lay.rect(tc, x1 + i, y2 - i - CT, x2 - i, y2 - i)
    lay.rect(tc, x1 + i, y1 + i + CT, x1 + i + CT, y2 - i - CT)
    lay.rect(tc, x2 - i - CT, y1 + i + CT, x2 - i, y2 - i - CT)
    m = (w - STRIPE) // 2
    for (a, b, c, d) in ((x1 + m, y1 + m, x2 - m, y1 + w - m), (x1 + m, y2 - w + m, x2 - m, y2 - m),
                         (x1 + m, y1 + m, x1 + w - m, y2 - m), (x2 - w + m, y1 + m, x2 - m, y2 - m)):
        lay.rect("metal1", a, b, c, d)
    return dict(xl=x1 + w // 2, xr=x2 - w // 2, yb=y1 + w // 2, yt=y2 - w // 2)
