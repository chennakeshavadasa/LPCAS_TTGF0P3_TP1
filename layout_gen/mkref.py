"""LVS reference: the schematic netlist (with the approved M1/M2/M5/M6 multiplier split) as subckt core."""
import re, sys
SRC = "../SCH/XSCHEM_SCH/SPICE_SCH/TTGF0P3_LPCAS_FC_OTA.spice"
MAP = {"ua[1]": "vinp", "ua[0]": "vinn", "ua[2]": "vbias", "ua[3]": "vout"}
txt = open(SRC).read().replace("\n+", " ")
out = [f".subckt {sys.argv[1]} vinp vinn vbias vout VAPWR VGND"]
for ln in txt.splitlines():
    if ln.startswith("XM") and not (len(sys.argv) > 3 and re.match(r"XM[DC][NP]\d", ln)):
        for a, b in MAP.items():
            ln = ln.replace(a, b)
        out.append(ln)
# dummies of the layout (gate, source, drain and body on the rail), from the generator metadata
import collections, json
if len(sys.argv) > 3:
    meta = json.load(open(sys.argv[3]))
    cnt = collections.Counter()
    for r in meta["rows"]:
        nd = sum(1 for u in r["units"] if u in ("D", "X"))
        if nd:
            cnt[(r["kind"], r["W"], r["L"])] += nd
    for i, ((k, W, L), n) in enumerate(sorted(cnt.items())):
        rail = "VGND" if k == "n" else "VAPWR"
        dev = "nfet_03v3" if k == "n" else "pfet_03v3"
        out.append(f"XMD{k.upper()}{i} {rail} {rail} {rail} {rail} {dev} L={L/1000:g}u W={W/1000:g}u nf=1 m={n}")
    dc = collections.Counter()
    for d in meta.get("decaps", []):
        dc[(d["kind"], d["W"], d["L"])] += d["n"]
    for i, ((k, W, L), n) in enumerate(sorted(dc.items())):
        dev = "nfet_03v3" if k == "n" else "pfet_03v3"
        rail = g = "VGND" if k == "n" else "VAPWR"   # fill dummies, Vgs = 0
        out.append(f"XMC{k.upper()}{i} {rail} {g} {rail} {rail} {dev} L={L/1000:g}u W={W/1000:g}u nf=1 m={n}")
out.append(".ends")
open(sys.argv[2], "w").write("\n".join(out) + "\n")
