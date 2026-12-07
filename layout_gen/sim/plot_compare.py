"""Plots of schematic vs RCX (post-layout) results. Usage: plot_compare.py <sim dir> <figure dir>"""
import json
import os
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

WD, FD = sys.argv[1], sys.argv[2]
os.makedirs(FD, exist_ok=True)
BLUE, ORANGE, AQUA, YELLOW, MAGENTA = "#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac"
GRID, INK, INK2 = "#e6e6e6", "#191919", "#666666"
STY = {"sch": dict(color=BLUE, ls="-", lw=2.0, label="schematic"),
       "rcx": dict(color=ORANGE, ls="--", lw=2.0, label="RCX (post-layout)")}
CORNERS = ["typical", "ff", "ss", "fs", "sf"]
plt.rcParams.update({"font.size": 11, "axes.edgecolor": "#999999", "axes.labelcolor": INK,
                     "xtick.color": INK2, "ytick.color": INK2, "axes.grid": True, "grid.color": GRID,
                     "axes.spines.top": False, "axes.spines.right": False})
res = json.load(open(os.path.join(WD, "results.json")))


def load(view, corner, tb):
    return np.loadtxt(os.path.join(WD, f"{view}_{corner}_{tb}.dat"))


def refline(ax, y, text, x=None):
    ax.axhline(y, color="#9a9a9a", lw=1, ls=":")
    if text:
        ax.text(x if x is not None else ax.get_xlim()[0], y, " " + text, color=INK2, va="bottom", fontsize=9)


# ---------------------------------------------------------------- 1. loop gain / phase
fig, (a1, a2) = plt.subplots(2, 1, figsize=(8, 7), sharex=True)
for v in ("sch", "rcx"):
    d = load(v, "typical", "stb")
    ph = np.degrees(np.unwrap(np.radians(d[:, 2])))
    ph -= 360 * round(ph[0] / 360)
    a1.semilogx(d[:, 0], d[:, 1], **STY[v])
    a2.semilogx(d[:, 0], ph, **STY[v])
r = res["sch_typical"], res["rcx_typical"]
a1.set_ylabel("loop gain (dB)")
a2.set_ylabel("phase (deg)")
a2.set_xlabel("frequency (Hz)")
a1.axhline(0, color="#9a9a9a", lw=1, ls=":")
a2.axhline(-180, color="#9a9a9a", lw=1, ls=":")
a2.text(1.5, -175, "-180 deg", color=INK2, fontsize=9)
a1.set_title("Loop gain, typical, CL = 50 pF: schematic vs RCX", loc="left", color=INK)
a1.text(0.98, 0.95, "schematic: A0 %.1f dB, UGF %.0f kHz, PM %.1f deg\nRCX:       A0 %.1f dB, UGF %.0f kHz, PM %.1f deg"
        % (r[0]["A0_dB"], r[0]["UGF_kHz"], r[0]["PM_deg"], r[1]["A0_dB"], r[1]["UGF_kHz"], r[1]["PM_deg"]),
        transform=a1.transAxes, ha="right", va="top", family="monospace", fontsize=9, color=INK)
a1.legend(loc="lower left", frameon=False)
fig.tight_layout()
fig.savefig(os.path.join(FD, "cmp_loopgain.png"), dpi=160)
plt.close(fig)

# ---------------------------------------------------------------- 2. PSRR and CMRR
fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 4.6))
for v in ("sch", "rcx"):
    d = load(v, "typical", "psrr")
    a1.semilogx(d[:, 0], -d[:, 1], **STY[v])
    s = load(v, "typical", "stb")
    c = load(v, "typical", "cmrr")
    a2.semilogx(s[:, 0], s[:, 1] - np.interp(np.log10(s[:, 0]), np.log10(c[:, 0]), c[:, 1]), **STY[v])
a1.set_title("PSRR (unity buffer, 1 V AC on VDD), typical", loc="left", color=INK)
a1.set_ylabel("PSRR (dB)")
a2.set_title("CMRR = Adm / Acm, typical", loc="left", color=INK)
a2.set_ylabel("CMRR (dB)")
for a in (a1, a2):
    a.set_xlabel("frequency (Hz)")
    a.legend(loc="lower left", frameon=False)
fig.tight_layout()
fig.savefig(os.path.join(FD, "cmp_psrr_cmrr.png"), dpi=160)
plt.close(fig)

# ---------------------------------------------------------------- 3. DC transfer, offset, transient
fig, (a1, a2, a3) = plt.subplots(1, 3, figsize=(15, 4.6))
for v in ("sch", "rcx"):
    d = load(v, "typical", "dc")
    a1.plot(d[:, 0], d[:, 1], **STY[v])
    a2.plot(d[:, 0], 1e3 * (d[:, 1] - d[:, 0]), **STY[v])
    t = load(v, "typical", "tran")
    a3.plot(1e6 * t[:, 0], t[:, 1], **STY[v])
a1.set_title("Unity buffer DC transfer", loc="left", color=INK)
a1.set_xlabel("VIN (V)")
a1.set_ylabel("VOUT (V)")
a2.set_title("VOUT - VIN (mV)", loc="left", color=INK)
a2.set_xlabel("VIN (V)")
a2.set_ylabel("VOUT - VIN (mV)")
a2.set_ylim(-20, 20)
refline(a2, 10, "+10 mV swing limit", 0.05)
refline(a2, -10, "-10 mV", 0.05)
a3.set_title("1 V step, CL = 50 pF", loc="left", color=INK)
a3.set_xlabel("time (us)")
a3.set_ylabel("VOUT (V)")
a3.set_xlim(15, 45)
for a in (a1, a2, a3):
    a.legend(loc="lower right", frameon=False)
fig.tight_layout()
fig.savefig(os.path.join(FD, "cmp_dc_tran.png"), dpi=160)
plt.close(fig)

# ---------------------------------------------------------------- 4. all corners, every metric (dot plot)
METRICS = [("A0_dB", "A0 (dB)"), ("UGF_kHz", "UGF (kHz)"), ("PM_deg", "phase margin (deg)"),
           ("IDD_uA", "supply current (uA)"), ("PSRR_10Hz_dB", "PSRR @ 10 Hz (dB)"),
           ("PSRR_1MHz_dB", "PSRR @ 1 MHz (dB)"), ("CMRR_10Hz_dB", "CMRR @ 10 Hz (dB)"),
           ("CMRR_1MHz_dB", "CMRR @ 1 MHz (dB)"), ("offset_mV", "systematic offset @ 1.5 V (mV)"),
           ("swing_lo_V", "swing low end (V)"), ("swing_hi_V", "swing high end (V)"),
           ("SR_V_per_us", "slew rate (V/us)")]
fig, axs = plt.subplots(3, 4, figsize=(16, 10))
x = np.arange(len(CORNERS))
for a, (k, lab) in zip(axs.flat, METRICS):
    a.plot(x - 0.08, [res[f"sch_{c}"][k] for c in CORNERS], "o", color=BLUE, ms=8, label="schematic")
    a.plot(x + 0.08, [res[f"rcx_{c}"][k] for c in CORNERS], "s", color=ORANGE, ms=8, mfc="white", mew=2,
           label="RCX")
    a.set_xticks(x)
    a.set_xticklabels(CORNERS)
    a.set_title(lab, loc="left", fontsize=10, color=INK)
    a.margins(y=0.25)
axs.flat[0].legend(loc="best", frameon=False, fontsize=9)
fig.suptitle("Schematic (filled circles) vs RCX (open squares), five process corners, 27 C", x=0.01,
             ha="left", color=INK)
fig.tight_layout()
fig.savefig(os.path.join(FD, "cmp_corners.png"), dpi=150)
plt.close(fig)

# ---------------------------------------------------------------- 5. markdown table
rows = ["| Metric | " + " | ".join(f"{c} sch | {c} RCX" for c in CORNERS) + " |",
        "|---|" + "---|" * (2 * len(CORNERS))]
for k, lab in METRICS + [("CMRR_10kHz_dB", "CMRR @ 10 kHz (dB)"), ("settle_1pct_us", "settling to 10 mV (us)")]:
    rows.append(f"| {lab} | " + " | ".join(f"{res[f'sch_{c}'][k]:.4g} | {res[f'rcx_{c}'][k]:.4g}" for c in CORNERS) + " |")
open(os.path.join(FD, "cmp_table.md"), "w").write("\n".join(rows) + "\n")
print("figures in", FD)
