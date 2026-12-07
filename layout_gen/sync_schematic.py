"""Put the layout dummies and decaps into the xschem schematics and the schematic netlist.

Dummies: gate, source, drain and body on the rail (VGND for NMOS, VAPWR for PMOS); no current, no effect on
the circuit. Decaps: NMOS gate on VAPWR with S/D/B on VGND, PMOS gate on VGND with S/D/B on VAPWR.
The device list comes from the layout generator (build/ref.spice), so schematic and layout always agree.
Idempotent: earlier MD* / MC* instances and the note are replaced.
"""
import re
import sys

REF = sys.argv[1] if len(sys.argv) > 1 else "build/ref.spice"
SCH = ["../SCH/XSCHEM_SCH/TTGF0P3_LPCAS_FC_OTA.sch", "../SCH/XSCHEM/TTGF0P3_LPCAS_FC_OTA.sch"]
NET = "../SCH/XSCHEM_SCH/SPICE_SCH/TTGF0P3_LPCAS_FC_OTA.spice"
TAG = "LAYOUT_DUMMIES_AND_DECAPS"

devs = []
for ln in open(REF):
    m = re.match(r"X(M[DC][NP]\d+) (\S+) (\S+) (\S+) (\S+) (\S+) L=(\S+) W=(\S+) nf=1 m=(\d+)", ln)
    if m:
        devs.append(m.groups())

GEOM = ('ad="\'int((nf+1)/2) * W/nf * 0.18u\'"\npd="\'2*int((nf+1)/2) * (W/nf + 0.18u)\'"\n'
        'as="\'int((nf+2)/2) * W/nf * 0.18u\'"\nps="\'2*int((nf+2)/2) * (W/nf + 0.18u)\'"\n'
        'nrd="\'0.18u / W\'" nrs="\'0.18u / W\'"\nsa=0 sb=0 sd=0')


def sch_block():
    out = [f"T {{{TAG}: layout dummies (all terminals on the rail) and VAPWR-VGND decoupling capacitors}} "
           "100 120 0 0 0.4 0.4 {}"]
    x, y = 140, 260
    for k, (name, d, g, s, b, model, L, W, m) in enumerate(devs):
        xi = x + k * 140
        out.append(f"C {{symbols/{model}.sym}} {xi} {y} 0 0 {{name={name}\nL={L}\nW={W}\nnf=1\nm={m}\n{GEOM}\n"
                   f"model={model}\nspiceprefix=X\n}}")
        # pins: D (20,-30) / S (20,30) for nfet, swapped for pfet; G (-20,0); B (20,0)
        dn, sn_ = (d, s)
        dpos, spos = ((20, -30), (20, 30)) if model.startswith("n") else ((20, 30), (20, -30))
        for pin, net, (dx, dy), rot in (("d", dn, dpos, 0), ("s", sn_, spos, 0), ("g", g, (-20, 0), 2),
                                         ("b", b, (20, 0), 0)):
            ex = xi + dx + (30 if rot == 0 else -30)
            out.append(f"N {xi + dx} {y + dy} {ex} {y + dy} {{lab={net}}}")
            out.append(f"C {{lab_pin.sym}} {ex} {y + dy} {rot} {0 if rot == 0 else 0} "
                       f"{{name=l_{name}_{pin} sig_type=std_logic lab={net}}}")
    return out


def strip_old(text):
    # remove an earlier inserted block (from the TAG note to the end of the file)
    i = text.find("T {" + TAG)
    return text if i < 0 else text[:i].rstrip("\n") + "\n"


for f in SCH:
    s = strip_old(open(f).read())
    s = s.rstrip("\n") + "\n" + "\n".join(sch_block()) + "\n"
    open(f, "w").write(s)

s = open(NET).read()
s = re.sub(r"\* " + TAG + r".*?(?=\*\*\.ends)", "", s, flags=re.S)
lines = [f"* {TAG}"]
for name, d, g, sr, b, model, L, W, m in devs:
    lines.append(f"X{name} {d} {g} {sr} {b} {model} L={L} W={W} nf=1 ad='int((nf+1)/2) * W/nf * 0.18u' "
                 f"as='int((nf+2)/2) * W/nf * 0.18u'\n+ pd='2*int((nf+1)/2) * (W/nf + 0.18u)' "
                 f"ps='2*int((nf+2)/2) * (W/nf + 0.18u)' nrd='0.18u / W' nrs='0.18u / W' sa=0 sb=0 sd=0 m={m}")
s = s.replace("**.ends", "\n".join(lines) + "\n**.ends", 1)
open(NET, "w").write(s)
print(f"{len(devs)} dummy / decap instances written")
