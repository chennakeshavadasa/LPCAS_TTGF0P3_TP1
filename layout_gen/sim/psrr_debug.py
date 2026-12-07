"""Find which parasitics of the RCX netlist set the PSRR and CMRR above 100 kHz.

Each experiment edits the extracted netlist (removes or equalises a group of capacitors, or shorts the wire
resistances) and reruns the PSRR (unity buffer, 1 V AC on VDD) and CMRR benches at the typical corner.
Also writes Adm, Acm and VDD-to-internal-node transfer functions for the explanation plots.
Usage: python3 psrr_debug.py [models dir] [out dir]
"""
import json
import os
import re
import subprocess
import sys

import numpy as np

ARGS = sys.argv[1:] + [None] * 2
sys.argv = sys.argv[:1]
import pex_compare as pc  # noqa: E402

MOD = ARGS[0] or pc.MOD
WD = ARGS[1] or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "psrr_dbg")
U = {"a": 1e-18, "f": 1e-15, "p": 1e-12, "n": 1e-9}


def val(s):
    return float(s[:-1]) * U[s[-1]] if s[-1] in U else float(s)


def base(n):
    return re.sub(r"\.(t|n)\d+$", "", n).split(".")[-1]


SIG = {"ip_lhs_dr", "ip_rhs_dr", "vbp_diode", "ua[3]", "mn_bot_lhs_dr", "mn_bot_rhs_dr", "vs_diffpair",
       "ua[0]", "ua[1]", "ua[2]", "VBIASCP", "VBIASCN", "net1", "net2", "net3", "net4"}


def variant(dut, kind):
    out = []
    for ln in dut.splitlines():
        w = ln.split()
        if ln.startswith("C") and len(w) >= 4:
            a, b = base(w[1]), base(w[2])
            pair = {a, b}
            if kind == "no_vdd_sig_cc" and "VAPWR" in pair and pair & SIG:
                continue
            if kind == "no_vdd_fold_cc" and "VAPWR" in pair and pair & {"ip_lhs_dr", "ip_rhs_dr"}:
                continue
            if kind == "no_vdd_cascbias_cc" and "VAPWR" in pair and pair & {"VBIASCP", "VBIASCN", "vbp_diode"}:
                continue
            if kind == "no_signal_cc" and len(pair) == 2 and pair <= SIG:
                continue
            if kind == "no_cc_at_all" and len(pair) == 2 and "0" not in pair:
                continue
        if ln.startswith("R") and kind == "no_wire_r" and len(w) >= 4:
            ln = f"{w[0]} {w[1]} {w[2]} 1e-3"
        out.append(ln)
    return "\n".join(out)


def run(tag, dut, body):
    out = os.path.join(WD, tag + ".dat")
    deck = (f"* {tag}\n.lib {MOD}/sm141064.ngspice typical\n.include {MOD}/design.ngspice\n{dut}\n"
            "Vdd vdd 0 3.3\nRb vdd vbias 2Meg\nCl vout 0 50p\n" + body.replace("{out}", out) + "\n.end\n")
    open(os.path.join(WD, tag + ".cir"), "w").write(deck)
    subprocess.run(["ngspice", "-b", tag + ".cir"], cwd=WD, capture_output=True, text=True, timeout=1200)
    return np.loadtxt(out)


PSRR = """Vp vinp 0 dc 1.5
X1 vinp vout vbias vout vdd 0 ota
.control
set wr_singlescale
alter Vdd ac = 1
ac dec 20 1 1e8
wrdata {out} db(v(vout))
.endc"""
CMRR = pc.BODIES["cmrr"]
STB = """Vp vinp 0 dc 1.5 ac 1
Lf vout vinn 1e9
Cf vinn 0 1e9
X1 vinp vinn vbias vout vdd 0 ota
.control
set wr_singlescale
ac dec 20 1 1e8
wrdata {out} db(v(vout))
.endc"""


def at(d, f):
    return float(np.interp(np.log10(f), np.log10(d[:, 0]), d[:, 1]))


if __name__ == "__main__":
    os.makedirs(WD, exist_ok=True)
    import shutil
    shutil.copy(os.path.join(MOD, "testing", ".spiceinit"), os.path.join(WD, ".spiceinit"))
    base_rcx = pc.rcx_dut()
    duts = {"schematic": pc.sch_dut(), "rcx": base_rcx}
    for k in ("no_vdd_fold_cc", "no_vdd_cascbias_cc", "no_vdd_sig_cc", "no_signal_cc", "no_cc_at_all", "no_wire_r"):
        duts["rcx_" + k] = variant(base_rcx, k)
    res = {}
    for name, d in duts.items():
        p = run(name + "_psrr", d, PSRR)
        c = run(name + "_cmrr", d, CMRR)
        a = run(name + "_adm", d, STB)
        res[name] = {f"PSRR_{lab}_dB": -at(p, f) for lab, f in (("100kHz", 1e5), ("1MHz", 1e6), ("3MHz", 3e6))}
        res[name].update({f"CMRR_{lab}_dB": at(a, f) - at(c, f) for lab, f in (("100kHz", 1e5), ("1MHz", 1e6), ("3MHz", 3e6))})
        print(name, {k: round(v, 1) for k, v in res[name].items()}, flush=True)
    json.dump(res, open(os.path.join(WD, "psrr_debug.json"), "w"), indent=1)
