"""Schematic vs RCX (post-layout) comparison of the OTA, all five corners.

DUTs
  sch : the schematic netlist SCH/XSCHEM_SCH/SPICE_SCH/TTGF0P3_LPCAS_FC_OTA.spice (incl. dummies / decaps)
  rcx : magic full RC extraction of the whole tile (layout_gen/build/pex/tt_um_rcx.spice), so the pad routes
        and power straps are included
Testbenches (as in the repository): VDD 3.3 V, 2 Meg from VDD to ua[2] (bias), CL 50 pF, VICM 1.5 V.
  stb  : loop gain (feedback closed for DC through 1 GH, opened for AC with 1 GF) -> A0, UGF, PM
  dc   : unity buffer, VIN 0 -> 3.3 V -> swing, offset at 1.5 V
  psrr : unity buffer, 1 V AC on VDD
  tran : unity buffer, 1 V -> 2 V step -> slew rate, settling
  cmrr : both inputs driven by the same AC source (DC loop closed by 1 GH) -> CMRR = Adm / Acm
  op   : supply current
Usage: python3 pex_compare.py <models dir> <out dir>
"""
import json
import os
import re
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
# gf180mcu_fd_pr ngspice models (sm141064.ngspice, design.ngspice): argument, $GF180_MODELS, or the open_pdks copy
MOD = (sys.argv[1] if len(sys.argv) > 1 else os.environ.get("GF180_MODELS")
       or os.path.join(os.environ.get("PDK_ROOT", "/usr/local/share/pdk"), "gf180mcuD", "libs.tech", "ngspice"))
WD = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "..", "build", "sim")
SCH = os.path.join(ROOT, "SCH/XSCHEM_SCH/SPICE_SCH/TTGF0P3_LPCAS_FC_OTA.spice")
RCX = os.path.join(ROOT, "layout_gen/build/pex/tt_um_rcx.spice")
CORNERS = ["typical", "ff", "ss", "fs", "sf"]
PINMAP = {"ua[1]": "vinp", "ua[0]": "vinn", "ua[2]": "vbias", "ua[3]": "vout", "VAPWR": "vdd", "VGND": "vss"}


def to_model(ln):
    """X... nfet_03v3 / pfet_03v3 instance -> M... nmos_3p3 / pmos_3p3 (the binned ngspice model cards)"""
    ln = "M" + ln[1:]
    return ln.replace("nfet_03v3", "nmos_3p3").replace("pfet_03v3", "pmos_3p3")


def sch_dut():
    txt = open(SCH).read().replace("\n+", " ")
    out = [".subckt ota vinp vinn vbias vout vdd vss"]
    for ln in txt.splitlines():
        if not ln.startswith("XM"):
            continue
        for a, b in PINMAP.items():
            ln = re.sub(r"(?<=\s)%s(?=\s)" % re.escape(a), b, ln)
        head = ln.split(" ad=")[0]
        mult = re.search(r"\bm=(\d+)\s*$", ln)
        w = float(re.search(r"\bW=(\S+)u", head).group(1)) * 1e-6
        geo = (f" ad={w*0.18e-6:.4e} as={w*0.18e-6:.4e} pd={2*(w+0.18e-6):.4e} ps={2*(w+0.18e-6):.4e}"
               f" nrd={0.18e-6/w:.4g} nrs={0.18e-6/w:.4g}")
        out.append(to_model(head.replace(" nf=1", "")) + geo + (f" m={mult.group(1)}" if mult else ""))
    out.append(".ends")
    return "\n".join(out)


def rcx_dut():
    txt = open(RCX).read().replace("\n+", " ")
    body, pins = [], None
    for ln in txt.splitlines():
        if ln.startswith(".subckt"):
            pins = ln.split()[2:]
            body.append(".subckt tt_um_rcx " + " ".join(pins))
        elif ln.startswith("X"):
            body.append(to_model(ln))
        elif ln[:1] in ("R", "C") or ln.startswith(".ends"):
            body.append(ln)
    conn, extra = [], []
    for i, p in enumerate(pins):
        if p in PINMAP:
            conn.append(PINMAP[p])
        else:
            conn.append(f"nc{i}")
            extra.append(f"Rnc{i} nc{i} 0 1e12")
    wrap = [".subckt ota vinp vinn vbias vout vdd vss", "Xt " + " ".join(conn) + " tt_um_rcx"] + \
           [e.replace(" 0 ", " vss ") for e in extra] + [".ends"]
    return "\n".join(body) + "\n" + "\n".join(wrap)


BODIES = {
    "stb": """Vp vinp 0 dc 1.5 ac 1
Lf vout vinn 1e9
Cf vinn 0 1e9
X1 vinp vinn vbias vout vdd 0 ota
.control
set wr_singlescale
op
let idd = -i(Vdd)
print idd
ac dec 50 1 1e8
let g = db(v(vout))
let ph = 180/pi*cph(v(vout))
wrdata {out} g ph
.endc""",
    "cmrr": """Vc cm 0 dc 1.5 ac 1
Rp cm vinp 1
Lf vout vinn 1e9
Cf vinn cm 1e9
X1 vinp vinn vbias vout vdd 0 ota
.control
set wr_singlescale
ac dec 50 1 1e8
let g = db(v(vout))
wrdata {out} g
.endc""",
    "dc": """Vp vinp 0 dc 1.5
X1 vinp vout vbias vout vdd 0 ota
.control
set wr_singlescale
dc Vp 0 3.3 0.01
wrdata {out} v(vout)
.endc""",
    "psrr": """Vp vinp 0 dc 1.5
X1 vinp vout vbias vout vdd 0 ota
.control
set wr_singlescale
alter Vdd ac = 1
ac dec 20 1 1e8
let p = db(v(vout))
wrdata {out} p
.endc""",
    "tran": """Vp vinp 0 pulse(1 2 20u 10n 10n 100u 200u)
X1 vinp vout vbias vout vdd 0 ota
.control
set wr_singlescale
tran 20n 120u
wrdata {out} v(vout)
.endc""",
}


def run(view, dut, corner, tb):
    tag = f"{view}_{corner}_{tb}"
    out = os.path.join(WD, tag + ".dat")
    deck = (f"* {tag}\n.lib {MOD}/sm141064.ngspice {corner}\n.include {MOD}/design.ngspice\n{dut}\n"
            f"Vdd vdd 0 3.3\nRb vdd vbias 2Meg\nCl vout 0 50p\n" + BODIES[tb].replace("{out}", out) + "\n.end\n")
    open(os.path.join(WD, tag + ".cir"), "w").write(deck)
    r = subprocess.run(["ngspice", "-b", tag + ".cir"], cwd=WD, capture_output=True, text=True, timeout=1200)
    open(out + ".log", "w").write(r.stdout + r.stderr)
    if not os.path.exists(out):
        sys.exit(f"{tag} failed:\n{r.stdout[-3000:]}\n{r.stderr[-3000:]}")
    return out


def metrics(view, dut, corner):
    m = {}
    f = run(view, dut, corner, "stb")
    a = np.loadtxt(f)
    fr, g, ph = a[:, 0], a[:, 1], a[:, 2]
    m["A0_dB"] = float(g[0])
    i = np.where(g < 0)[0][0]
    ugf = float(np.interp(0, [g[i], g[i - 1]], [fr[i], fr[i - 1]]))
    p = np.degrees(np.unwrap(np.radians(ph)))
    p -= 360 * round(p[0] / 360)
    m["UGF_kHz"] = ugf / 1e3
    m["PM_deg"] = float(180 + np.interp(np.log10(ugf), np.log10(fr), p))
    m["IDD_uA"] = float(re.search(r"idd\s*=\s*(\S+)", open(f + ".log").read()).group(1)) * 1e6
    adm = a
    c = np.loadtxt(run(view, dut, corner, "cmrr"))
    cm = adm[:, 1] - np.interp(np.log10(adm[:, 0]), np.log10(c[:, 0]), c[:, 1])
    m["CMRR_10Hz_dB"] = float(np.interp(1, np.log10(adm[:, 0]), cm))
    m["CMRR_10kHz_dB"] = float(np.interp(4, np.log10(adm[:, 0]), cm))
    m["CMRR_1MHz_dB"] = float(np.interp(6, np.log10(adm[:, 0]), cm))
    a = np.loadtxt(run(view, dut, corner, "dc"))
    vin, vo = a[:, 0], a[:, 1]
    ok = vin[np.abs(vo - vin) < 0.01]
    m["swing_lo_V"], m["swing_hi_V"] = float(ok.min()), float(ok.max())
    m["offset_mV"] = 1e3 * float(np.interp(1.5, vin, vo - vin))
    a = np.loadtxt(run(view, dut, corner, "psrr"))
    m["PSRR_10Hz_dB"] = -float(np.interp(1, np.log10(a[:, 0]), a[:, 1]))
    m["PSRR_1MHz_dB"] = -float(np.interp(6, np.log10(a[:, 0]), a[:, 1]))
    a = np.loadtxt(run(view, dut, corner, "tran"))
    t, v = a[:, 0], a[:, 1]
    sel = (t > 20e-6) & (t < 70e-6)
    m["SR_V_per_us"] = float((np.diff(v[sel]) / np.diff(t[sel])).max() / 1e6)
    final = v[(t > 60e-6) & (t < 70e-6)].mean()
    late = (t > 20e-6) & (np.abs(v - final) > 0.01)
    m["settle_1pct_us"] = float((t[late].max() - 20e-6) * 1e6) if late.any() else 0.0
    return m


if __name__ == "__main__":
    os.makedirs(WD, exist_ok=True)
    import shutil
    shutil.copy(os.path.join(MOD, "testing", ".spiceinit"), os.path.join(WD, ".spiceinit"))
    duts = {"sch": sch_dut(), "rcx": rcx_dut()}
    res = {}
    for c in CORNERS:
        for v, d in duts.items():
            res[f"{v}_{c}"] = metrics(v, d, c)
            print(v, c, {k: round(x, 4) for k, x in res[f"{v}_{c}"].items()}, flush=True)
    json.dump(res, open(os.path.join(WD, "results.json"), "w"), indent=1)
