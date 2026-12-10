"""Top level tt_um_LPCAS_TTGF0P3_TP1: Tiny Tapeout gf180 analog 1x2 tile with the OTA core.

* The core is centred at x = 287.56 um, exactly half way between the ua[1] (VINP) and ua[0] (VINN) pads,
  so the two input routes are mirror images of each other (same length, same layers, same vias).
* VOUT (ua[3]) and VBIAS (ua[2]) leave the core bottom and run on metal4 to their pads; the jog heights are
  ordered so that no metal4 route crosses another.
* VAPWR reaches the core on a metal3 strap, VGND on a metal3 / metal4 strap, both from the power stripes
  of the tile (VGND x = 4 um, VAPWR x = 18 um, VDPWR x = 32 um, 10 um wide, metal4).
* Artwork (art.py): lab, institute and author names, an op-amp logo and a frame in floating metal4, in the free
  area above the core and the power straps (x 56 to 322 um, y 166 to 318 um).
* Shloka (make_shloka.py): the Sri Rudram dedication to Lord Shiva in Devanagari, floating metal4, in the free
  area left of the core between the pad routes and the power straps (x 56 to 264 um, y 42 to 146 um).
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from lay180 import Layout, sn
from art import artwork, shloka

TOP = "tt_um_LPCAS_TTGF0P3_TP1"
CORE = "tt_um_LPCAS_TTGF0P3_TP1_ota_core"
build = sys.argv[1] if len(sys.argv) > 1 else "build"
meta = json.load(open(os.path.join(build, CORE + ".json")))

CX = 287560                       # (ua[1] centre + ua[0] centre) / 2
PIN = {"vinn": 309400, "vinp": 265720, "vbias": 222040, "vout": 178360}   # pad centres, y = 0 .. 1 um
X0, Y0, X1, Y1 = meta["bbox_nm"]
CY = sn(30000 - meta["exit_bottom"] + 6000)   # exit bottom of the core 6 um above y = 30 um
STRIPES = [("VGND", 4000), ("VAPWR", 18000), ("VDPWR", 32000)]
SW = 10000

t = Layout(TOP)
bus = meta["bus"]
exit_y = CY + meta["exit_bottom"]
# jog heights: vout highest, then vbias, then the two inputs (same height: mirror images)
JOG = {"vout": exit_y - 1500, "vbias": exit_y - 3500, "vinp": exit_y - 5500, "vinn": exit_y - 5500}
BXS = {"vinp": CX + bus["vinp"][0], "vinn": CX + bus["vinn"][0], "vout": CX + bus["vout"][0],
       "vbias": CX + min(bus["vbias"])}
SIGW = 1000
for net, x in BXS.items():
    yj = JOG[net]
    t.vwire("metal3", x, exit_y + 400, yj - 300, 400)
    t.via3(x, yj)
    t.hwire("metal4", x, PIN[net], yj, SIGW)
    t.vwire("metal4", PIN[net], yj + SIGW // 2, 0, SIGW)

# ------------------------------------------------------------------------------------ power
ytop = CY + meta["power_top"]
Y_GND = ytop + 1500           # VGND strap (m4 over the core, m3 under the stripes)
Y_PWR = ytop + 5000           # VAPWR strap (m3)
PW = 2000
xg = [CX + x for x in meta["power_x"]["VGND"]]
xa = [CX + x for x in meta["power_x"]["VAPWR"]]
for x in xg:                  # VGND buses up to the VGND strap, via3 onto the m4 strap
    t.vwire("metal3", x, ytop - 400, Y_GND + PW // 2, 1200)
    for dy in (-450, 450):
        t.via3(x, Y_GND + dy)
for x in xa:                  # VAPWR buses up into the m3 strap
    t.vwire("metal3", x, ytop - 400, Y_PWR + PW // 2, 1200)
X_M3M4 = 47000                # VGND changes from m3 (under the stripes) to m4 (over the core) here
t.hwire("metal4", X_M3M4 - 1000, max(xg) + 600, Y_GND, PW)
t.hwire("metal3", 4000, X_M3M4 + 1000, Y_GND, PW)
t.via_array("via3", X_M3M4 - 1000, Y_GND - PW // 2, X_M3M4 + 1000, Y_GND + PW // 2)
t.via_array("via3", 4000 + 1000, Y_GND - PW // 2, 4000 + SW - 1000, Y_GND + PW // 2)
t.hwire("metal3", 18000, max(xa) + 600, Y_PWR, PW)
t.via_array("via3", 18000 + 1000, Y_PWR - PW // 2, 18000 + SW - 1000, Y_PWR + PW // 2)

# ------------------------------------------------------------------------------------ artwork
ART_BOX = (56000, 166000, 322000, 318000)
assert ART_BOX[1] > Y_PWR + PW // 2 + 5000, "artwork too close to the power straps"
for r in artwork(*ART_BOX):
    t.rect("metal4", *r)
SHLOKA_BOX = (56000, 42000, 264000, 146000)
assert SHLOKA_BOX[3] < Y_GND - PW // 2 - 5000, "shloka too close to the VGND strap"
assert SHLOKA_BOX[2] < CX + X0 - 5000, "shloka too close to the core"
assert SHLOKA_BOX[1] > max(JOG.values()) + SIGW + 5000, "shloka too close to the pad routes"
for r in shloka(*SHLOKA_BOX):
    t.rect("metal4", *r)

# ------------------------------------------------------------------------------------ tcl
lines = [
    "def read tt_analog_1x2_pgvaa.def",
    "cellname rename tt_um_template " + TOP,
    "load " + TOP,
    "snap internal",
]
for name, x in STRIPES:
    lines += [f"box {x/1000}um 10um {x/1000}um 320.36um", f"box width {SW/1000}um", "paint metal4",
              f"label {name} FreeSans 0.25u -metal4", "port make",
              "port use " + ("ground" if name == "VGND" else "power"), "port class bidirectional",
              "port connections n s e w"]
lines += [f"box {CX/1000:.3f}um {CY/1000:.3f}um {CX/1000:.3f}um {CY/1000:.3f}um",
          f"getcell {CORE} child 0 0"]
body = t.tcl().splitlines()[3:]          # drop load / snap / box from the generic emitter
lines += body
lines += ["select top cell", f"save {TOP}"]
open(os.path.join(build, TOP + ".tcl"), "w").write("\n".join(lines) + "\n")
json.dump(dict(CX=CX, CY=CY, jog=JOG, bus_x=BXS, y_gnd=Y_GND, y_pwr=Y_PWR),
          open(os.path.join(build, TOP + ".json"), "w"), indent=1)
print("core placed at", CX / 1000, CY / 1000, "core y range", (CY + Y0) / 1000, (CY + Y1) / 1000)
