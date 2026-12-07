"""Monte Carlo of the random device mismatch (input offset) for the schematic and the RCX netlist (typical corner,
200 samples per view).

Mismatch model: the one of the GF180MCU PDK (sm141064.ngspice, nmos_3p3_sab / pmos_3p3_sab subcircuits), applied
to every transistor of the netlist as instance parameters, since the plain nmos_3p3 / pmos_3p3 cards that the
schematic and the extraction use carry no mismatch:
    sigma(VT)   = 0.7071 * A_VT / sqrt(Leff * Weff)      A_VT = 7.148 mV um (NMOS), 6.660 mV um (PMOS)
    sigma(b)/b  = 0.7071 * A_b  / sqrt(Leff * Weff)      A_b  = 0.7008 % um (NMOS), 0.2833 % um (PMOS)
    Leff = L - 0.15 um, Weff = W + 0.10 um
(A_VT, A_b are the PDK's pair coefficients, so 0.7071 gives the single device.) A device with multiplier m is m
independent units: sigma / sqrt(m). VT enters as delvto, beta as mulu0 (BSIM4 instance parameters), both set
with alter before each operating point, so the netlist is parsed once.
Bench: unity-gain buffer, VIN = 1.5 V, VDD 3.3 V, 2 Meg bias resistor, CL 50 pF; offset = VOUT - VIN
(the loop gain is 80 dB, so this is the input-referred offset within 0.01 %). Global process variation is not
included (typical corner only).
Also the offset sensitivity of the schematic to each device (1 mV delvto, 1 % mulu0), so that the contribution of
each device to sigma(Vos) is known.
Usage: python3 mc_mismatch.py [models dir] [out dir] [samples]  (default 200)
"""
import json
import os
import re
import shutil
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ARGS = sys.argv[1:] + [None] * 4
sys.argv = sys.argv[:1]
import pex_compare as pc  # noqa: E402  (reuses the DUT builders)

MOD = ARGS[0] or pc.MOD
WD = ARGS[1] or os.path.join(HERE, "..", "build", "mc")
N_TYP = int(ARGS[2] or 200)
A_VT = {"n": 7.148e-3, "p": 6.660e-3}      # V um, pair
A_B = {"n": 0.7008e-2, "p": 0.2833e-2}     # 1 um, pair


def devices(dut, prefix):
    """(alter name, kind, W um, L um, m) of every transistor of a DUT text"""
    out = []
    for ln in dut.splitlines():
        if not ln.startswith("M"):
            continue
        name = ln.split()[0].lower()
        kind = "n" if "nmos_3p3" in ln else "p"
        w = float(re.search(r"\b[wW]=([\d.]+)u", ln).group(1))
        l_ = float(re.search(r"\b[lL]=([\d.]+)u", ln).group(1))
        m = re.search(r"\bm=(\d+)", ln)
        out.append((f"@m.{prefix}.{name}", kind, w, l_, int(m.group(1)) if m else 1))
    return out


def sigmas(devs):
    s_vt, s_b = [], []
    for _, k, w, l_, m in devs:
        a = np.sqrt((l_ - 0.15) * (w + 0.10) * m)
        s_vt.append(0.7071 * A_VT[k] / a)
        s_b.append(0.7071 * A_B[k] / a)
    return np.array(s_vt), np.array(s_b)


def deck(dut, corner, ctrl):
    return (f"* mc\n.lib {MOD}/sm141064.ngspice {corner}\n.include {MOD}/design.ngspice\n{dut}\n"
            "Vdd vdd 0 3.3\nRb vdd vbias 2Meg\nCl vout 0 50p\nVp vinp 0 dc 1.5\n"
            "X1 vinp vout vbias vout vdd 0 ota\n.control\n" + ctrl + "\n.endc\n.end\n")


def run_ops(tag, dut, corner, alters):
    """alters: list (one per op) of lists of (param, value). Returns VOUT - VIN (V) of each op."""
    ctrl = []
    for k, al in enumerate(alters):
        ctrl += [f"alter {p}={v:.6g}" for p, v in al]
        ctrl += ["op", "let osuv = 1e6 * (v(vout) - 1.5)", f"echo OS{k} $&osuv"]
    f = os.path.join(WD, tag + ".cir")
    open(f, "w").write(deck(dut, corner, "\n".join(ctrl)))
    r = subprocess.run(["ngspice", "-b", f], cwd=WD, capture_output=True, text=True, timeout=7200)
    open(f + ".log", "w").write(r.stdout[-20000:] + r.stderr[-5000:])
    v = dict((int(a), float(b)) for a, b in re.findall(r"^OS(\d+) (\S+)", r.stdout, re.M))
    if len(v) != len(alters):
        sys.exit(f"{tag}: {len(v)} of {len(alters)} operating points\n{r.stdout[-2000:]}\n{r.stderr[-2000:]}")
    return np.array([v[k] for k in range(len(alters))]) * 1e-6


def mc(view, dut, prefix, corner, n, seed):
    devs = devices(dut, prefix)
    svt, sb = sigmas(devs)
    rng = np.random.default_rng(seed)
    dvt = rng.standard_normal((n, len(devs))) * svt
    db = rng.standard_normal((n, len(devs))) * sb
    alters = [[(d[0] + "[delvto]", dvt[i, j]) for j, d in enumerate(devs)] +
              [(d[0] + "[mulu0]", 1 + db[i, j]) for j, d in enumerate(devs)] for i in range(n)]
    nominal = run_ops(f"{view}_{corner}_nom", dut, corner, [[]])[0]
    os_ = run_ops(f"{view}_{corner}_mc", dut, corner, alters)
    return nominal, os_, len(devs)


def sensitivity(dut, prefix):
    """d(Vos)/d(VT) and d(Vos)/d(beta/beta) of every schematic device -> sigma contribution"""
    devs = devices(dut, prefix)
    svt, sb = sigmas(devs)
    al = [[]]
    for d in devs:
        al += [[(d[0] + "[delvto]", 1e-3)], [(d[0] + "[delvto]", 0.0), (d[0] + "[mulu0]", 1.01)],
               [(d[0] + "[mulu0]", 1.0)]]
    v = run_ops("sch_typical_sens", dut, "typical", al)
    out = []
    for j, d in enumerate(devs):
        s_vt = (v[1 + 3 * j] - v[0]) / 1e-3          # V / V
        s_b = (v[2 + 3 * j] - v[0]) / 0.01           # V / (relative beta)
        out.append(dict(dev=d[0].split(".")[-1][1:].upper(), kind=d[1], W=d[2], L=d[3], m=d[4],
                        sigma_vt_mV=1e3 * svt[j], sigma_b_pct=100 * sb[j], dVos_dVT=s_vt,
                        dVos_db_mV_per_pct=1e3 * s_b * 0.01,
                        contrib_vt_mV=1e3 * abs(s_vt) * svt[j], contrib_b_mV=1e3 * abs(s_b) * sb[j]))
    return out


if __name__ == "__main__":
    os.makedirs(WD, exist_ok=True)
    shutil.copy(os.path.join(MOD, "testing", ".spiceinit"), os.path.join(WD, ".spiceinit"))
    duts = {"sch": (pc.sch_dut(), "x1"), "rcx": (pc.rcx_dut(), "x1.xt")}
    res = {"model": dict(A_VT_mVum=A_VT, A_beta_pct_um=A_B), "runs": {}}
    sens = sensitivity(*duts["sch"])
    res["sensitivity"] = sens
    tot = np.sqrt(sum(s["contrib_vt_mV"] ** 2 + s["contrib_b_mV"] ** 2 for s in sens))
    print(f"sensitivity estimate of sigma(Vos): {tot:.3f} mV", flush=True)
    for ci, c in enumerate(["typical"]):
        n = N_TYP
        for vi, (v, (dut, pre)) in enumerate(duts.items()):
            nom, os_, nd = mc(v, dut, pre, c, n, seed=1000 * ci + vi)
            np.savetxt(os.path.join(WD, f"{v}_{c}_offset.dat"), os_ * 1e3, fmt="%.5f")
            r = dict(n=n, devices=nd, nominal_mV=1e3 * nom, mean_mV=1e3 * os_.mean(), sigma_mV=1e3 * os_.std(ddof=1),
                     min_mV=1e3 * os_.min(), max_mV=1e3 * os_.max())
            res["runs"][f"{v}_{c}"] = r
            print(v, c, {k: round(x, 4) for k, x in r.items()}, flush=True)
            json.dump(res, open(os.path.join(WD, "mc_results.json"), "w"), indent=1)
