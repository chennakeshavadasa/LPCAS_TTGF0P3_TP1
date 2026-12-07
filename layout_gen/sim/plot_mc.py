"""Figures of the mismatch Monte Carlo. Usage: plot_mc.py <mc dir> <figure dir>"""
import json
import os
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

WD, FD = sys.argv[1], sys.argv[2]
BLUE, ORANGE, INK, INK2 = "#257de0", "#f47230", "#191919", "#666666"
plt.rcParams.update({"font.size": 11, "axes.edgecolor": "#999999", "axes.grid": True, "grid.color": "#e6e6e6",
                     "axes.spines.top": False, "axes.spines.right": False, "xtick.color": INK2, "ytick.color": INK2})
r = json.load(open(os.path.join(WD, "mc_results.json")))

fig, (a1, a2) = plt.subplots(1, 2, figsize=(14, 5), gridspec_kw=dict(width_ratios=[1.1, 1]))
bins = np.linspace(-6, 6, 37)
for v, col, lab, hatch in (("sch", BLUE, "schematic", None), ("rcx", ORANGE, "RCX (post-layout)", "//")):
    d = np.loadtxt(os.path.join(WD, f"{v}_typical_offset.dat"))
    s = r["runs"][f"{v}_typical"]
    a1.hist(d, bins, histtype="step", lw=2, color=col, ls="-" if v == "sch" else "--",
            label=f"{lab}: mean {s['mean_mV']:.2f} mV, sigma {s['sigma_mV']:.2f} mV, n = {s['n']}")
    x = np.linspace(-6, 6, 300)
    a1.plot(x, s["n"] * (bins[1] - bins[0]) * np.exp(-0.5 * ((x - s["mean_mV"]) / s["sigma_mV"]) ** 2)
            / (s["sigma_mV"] * np.sqrt(2 * np.pi)), color=col, lw=1.2, ls="--" if v == "rcx" else "-")
for k in (-3, 3):
    sg = r["runs"]["rcx_typical"]["sigma_mV"]
    a1.axvline(k * sg, color="#9a9a9a", ls=":", lw=1)
    a1.text(k * sg, a1.get_ylim()[1] * 0.97, f" {'+' if k > 0 else '-'}3 sigma RCX\n {k * sg:+.1f} mV", color=INK2,
            fontsize=9, va="top")
a1.set_xlabel("input offset VOUT - VIN (mV), unity buffer at 1.5 V")
a1.set_ylabel("samples per 0.33 mV bin")
a1.set_title("Mismatch Monte Carlo, typical, 27 C", loc="left", color=INK)
a1.legend(loc="upper left", frameon=False, fontsize=9, bbox_to_anchor=(0, -0.13))

sens = sorted(r["sensitivity"], key=lambda s: -(s["contrib_vt_mV"] ** 2 + s["contrib_b_mV"] ** 2))
sens = [s for s in sens if not s["dev"].startswith(("MD", "MC"))][:10][::-1]
y = np.arange(len(sens))
a2.barh(y + 0.2, [s["contrib_vt_mV"] for s in sens], 0.38, color=BLUE, label="VT mismatch")
a2.barh(y - 0.2, [s["contrib_b_mV"] for s in sens], 0.38, color=ORANGE, hatch="//", label="beta mismatch")
a2.set_yticks(y)
a2.set_yticklabels([f"{s['dev']}  ({'n' if s['kind'] == 'n' else 'p'} {s['W']:g}/{s['L']:g} x{s['m']})" for s in sens])
for i, s in enumerate(sens):
    a2.text(s["contrib_vt_mV"] + 0.01, i + 0.2, f"{s['contrib_vt_mV']:.2f}", va="center", fontsize=9, color=INK)
tot = np.sqrt(sum(s["contrib_vt_mV"] ** 2 + s["contrib_b_mV"] ** 2 for s in r["sensitivity"]))
a2.set_xlabel("contribution to sigma(Vos) (mV)  = |dVos/dP| x sigma(P)")
a2.set_title(f"Who sets the offset (schematic, sum in quadrature {tot:.2f} mV)", loc="left", color=INK)
a2.legend(loc="lower right", frameon=False)
fig.tight_layout()
fig.savefig(os.path.join(FD, "mc_offset.png"), dpi=160)
print("ok")
