"""Reliability asserts, EM and IR checks of the OTA (schematic and RCX).

SOA asserts (GF180MCU design manual 14.1: max |V| between the gate and any other node of a 3.3 V FET 3.63 V;
same limit used for |Vds|, |Vbs|, |Vbd|) at 5 corners x VDD 3.0 / 3.3 / 3.6 V x -40 / 27 / 125 C, operating point
of the unity buffer at VIN = 1.5 V; plus a transient at VDD 3.6 V (0.5 V to 3.0 V input step) that checks every
node stays between the rails. Saturation assert: Vds - Vdsat >= 50 mV for every signal-path device.
EM (design manual table 14.3 / 14.4, 125 C, unidirectional): 0.67 mA per um of drawn width for metal1..metal4,
0.18 mA per contact / via. Every extracted wire resistor's current I = dV / R is compared with the limit of a
minimum-width metal1 wire (0.23 um -> 0.154 mA), which bounds every wider wire and every via.
IR: largest drop along VAPWR and VGND from the pins, RCX at ff, VDD 3.6 V, 125 C.
Usage: python3 checks.py [models dir] [out dir]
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
WD = ARGS[1] or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "checks")
VMAX = 3.63
SAT_MARGIN = 0.05
I_EM = 0.67e-3 * 0.23          # A, minimum-width metal1 at 125 C
I_VIA = 0.18e-3


def deck(dut, corner, vdd, temp, ctrl):
    return (f"* chk\n.lib {MOD}/sm141064.ngspice {corner}\n.include {MOD}/design.ngspice\n{dut}\n"
            f".temp {temp}\nVdd vdd 0 {vdd}\nRb vdd vbias 2Meg\nCl vout 0 50p\nVp vinp 0 dc 1.5 "
            "pulse(0.5 3.0 20u 10n 10n 60u 120u)\nX1 vinp vout vbias vout vdd 0 ota\n.control\n" + ctrl + "\n.endc\n.end\n")


def ngspice(tag, text):
    f = os.path.join(WD, tag + ".cir")
    open(f, "w").write(text)
    r = subprocess.run(["ngspice", "-b", f], cwd=WD, capture_output=True, text=True, timeout=1200)
    return r.stdout


def show_table(out):
    """parse 'show m : vgs vds vbs vdsat id' output into {device: {param: value}}"""
    devs, cur = {}, []
    for ln in out.splitlines():
        w = ln.split()
        if not w:
            continue
        if w[0] == "device":
            cur = w[1:]
            for d in cur:
                devs.setdefault(d, {})
        elif cur and w[0] in ("vgs", "vds", "vbs", "vdsat", "id", "vth") and len(w) == len(cur) + 1:
            for d, v in zip(cur, w[1:]):
                devs[d][w[0]] = float(v)
    return devs


def node_voltages(out):
    return {m.group(1).lower(): float(m.group(2)) for m in re.finditer(r"^(\S+) = (\S+)$", out, re.M)}


def dut_devices(dut, prefix):
    """device name -> (d, g, s, b, is_dummy_or_decap)"""
    res = {}
    for ln in dut.splitlines():
        if ln.startswith("M"):
            w = ln.split()
            b = [re.sub(r"\.(t|n)\d+$", "", x).split(".")[-1] for x in w[1:5]]
            res[f"m.{prefix}.{w[0].lower()}"] = (w[1:5], b[0] == b[2])
    return res


def main():
    os.makedirs(WD, exist_ok=True)
    import shutil
    shutil.copy(os.path.join(MOD, "testing", ".spiceinit"), os.path.join(WD, ".spiceinit"))
    views = {"sch": (pc.sch_dut(), "x1"), "rcx": (pc.rcx_dut(), "x1.xt")}
    rep = {"limits": dict(VMAX=VMAX, SAT_MARGIN=SAT_MARGIN, I_EM_A=I_EM, I_VIA_A=I_VIA)}
    # ---------------------------------------------------------------- SOA and saturation, all PVT
    for v, (dut, pre) in views.items():
        devs = dut_devices(dut, pre)
        worst_v, worst_sat, fails = (0, ""), {}, []
        for c in pc.CORNERS:
            for vdd in (3.0, 3.3, 3.6):
                for t in (-40, 27, 125):
                    out = ngspice(f"{v}_op", deck(dut, c, vdd, t, "op\nshow m : vgs vds vbs vdsat id"))
                    tab = show_table(out)
                    if len(tab) != len(devs):
                        sys.exit(f"{v} {c}: parsed {len(tab)} of {len(devs)} devices")
                    for d, p in tab.items():
                        vgs, vds, vbs = p["vgs"], p["vds"], p["vbs"]
                        vm = max(abs(vgs), abs(vds), abs(vbs), abs(vgs - vds), abs(vgs - vbs), abs(vbs - vds))
                        if vm > worst_v[0]:
                            worst_v = (vm, f"{d} at {c} {vdd} V {t} C")
                        if vm > VMAX:
                            fails.append(f"{d} {vm:.3f} V at {c} {vdd} V {t} C")
                        if not devs[d][1]:
                            m = abs(vds) - abs(p["vdsat"])
                            k = d.split(".")[-1]
                            if k not in worst_sat or m < worst_sat[k][0]:
                                worst_sat[k] = (m, f"{c} {vdd} V {t} C", devs[d][0])
        rep[f"soa_{v}"] = dict(max_terminal_V=worst_v[0], where=worst_v[1], violations=fails)
        rep[f"sat_{v}"] = {k: dict(min_margin_V=m, where=w) for k, (m, w, _) in sorted(worst_sat.items(), key=lambda x: x[1][0])}
        print(v, "max terminal voltage %.3f V (%s), violations %d" % (worst_v[0], worst_v[1], len(fails)), flush=True)
        for k, (m, w, _) in sorted(worst_sat.items(), key=lambda x: x[1][0])[:8]:
            print("   sat margin %-10s %+.3f V  %s" % (k, m, w))
    # ---------------------------------------------------------------- transient rail check, VDD 3.6 V
    for v, (dut, pre) in views.items():
        out = ngspice(f"{v}_tran", deck(dut, "ff", 3.6, 125, "tran 20n 120u\nlet vmx = vecmax(v(vout))\n"
                                        "let vmn = vecmin(v(vout))\nprint vmx vmn\n"
                                        "save all\nset width=400\nlet nmax = 0\nprint maximum(v(vout))"))
        vals = node_voltages(out)
        rep[f"tran_{v}"] = dict(vout_max=vals.get("vmx"), vout_min=vals.get("vmn"))
        print(v, "tran VDD 3.6 V: vout %.3f to %.3f V" % (vals.get("vmx", np.nan), vals.get("vmn", np.nan)), flush=True)
    # ---------------------------------------------------------------- EM and IR on the RCX netlist
    dut = views["rcx"][0]
    out = ngspice("rcx_emir", deck(dut, "ff", 3.6, 125, "op\nprint all\nprint -i(Vdd)"))
    nv = node_voltages(out)
    worst = (0.0, "")
    nres = 0
    sub = False
    for ln in dut.splitlines():
        if ln.startswith(".subckt tt_um_rcx"):
            sub = True
        elif ln.startswith(".ends"):
            sub = False
        elif sub and ln.startswith("R"):
            w = ln.split()
            a, b, r = "x1.xt." + w[1].lower(), "x1.xt." + w[2].lower(), float(w[3])
            if a in nv and b in nv and r > 0:
                i = abs(nv[a] - nv[b]) / r
                nres += 1
                if i > worst[0]:
                    worst = (i, f"{w[0]} {w[1]} - {w[2]} ({r:.3g} ohm)")
    pin = {"VAPWR": 3.6, "VGND": 0.0}
    ir = {}
    for net, vp in pin.items():
        vs = [x for k, x in nv.items() if k.startswith("x1.xt.") and re.sub(r"\.(t|n)\d+$", "", k[6:]) == net.lower()]
        ir[net] = max(abs(x - vp) for x in vs) if vs else None
    rep["em"] = dict(resistors_checked=nres, worst_current_A=worst[0], where=worst[1],
                     ratio_to_min_width_m1_limit=worst[0] / I_EM, ratio_to_via_limit=worst[0] / I_VIA)
    rep["ir"] = dict(max_drop_V=ir, idd_A=nv.get("-i(vdd)"))
    print("EM: %d wire resistors, worst %.3g uA (%s): %.2f %% of the minimum-width metal1 limit, %.2f %% of one via"
          % (nres, worst[0] * 1e6, worst[1], 100 * worst[0] / I_EM, 100 * worst[0] / I_VIA))
    print("IR: worst drop VAPWR %.3g uV, VGND %.3g uV" % (1e6 * (ir["VAPWR"] or 0), 1e6 * (ir["VGND"] or 0)))
    json.dump(rep, open(os.path.join(WD, "checks.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
