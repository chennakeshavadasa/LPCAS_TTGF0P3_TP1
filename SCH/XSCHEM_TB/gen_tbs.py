"""Generate the xschem testbenches of the OTA, each in a schematic and an RCX (post-layout) version.

  tb_ota_stb_{sch,rcx}.sch            loop gain (A0, UGF, PM) and supply current
  tb_ota_cmrr_{sch,rcx}.sch           differential gain, common-mode gain and CMRR in one AC run
  tb_ota_dc_psrr_tran_{sch,rcx}.sch   unity buffer: DC transfer and offset, PSRR, 1 V step (slew, settling)
  tb_ota_mc_{sch,rcx}.sch             mismatch Monte Carlo of the input offset (200 runs)

The schematic view uses ../XSCHEM/TTGF0P3_LPCAS_FC_OTA.sym, the RCX view TTGF0P3_LPCAS_FC_OTA_rcx.sym, a
copy of the same symbol whose netlist is the RC extraction of the whole tile (rcx/TTGF0P3_LPCAS_FC_OTA_rcx.spice).
Run from this directory: python3 gen_tbs.py [path of the magic RCX netlist]
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SYM = os.path.join(HERE, "..", "XSCHEM", "TTGF0P3_LPCAS_FC_OTA.sym")
RCX_IN = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "..", "layout_gen", "build", "pex",
                                                              "tt_um_rcx.spice")
sym = open(SYM).read()
PINS = re.findall(r"^B 5 (\S+) (\S+) \S+ \S+ \{name=(\S+)", sym, re.M)
PIN_XY = {n: (round(float(x) + 2.5), round(float(y) + 2.5)) for x, y, n in PINS}
ORDER = [n for _, _, n in PINS]

# ------------------------------------------------------------------ RCX symbol and netlist
os.makedirs(os.path.join(HERE, "rcx"), exist_ok=True)
rsym = sym.replace('format="@name @pinlist @symname"',
                   'format="@name @pinlist TTGF0P3_LPCAS_FC_OTA_rcx"\n'
                   'spice_sym_def="tcleval(.include [file normalize $::OTA_TB_DIR/rcx/TTGF0P3_LPCAS_FC_OTA_rcx.spice])"')
rsym = rsym.replace("T {@symname}", "T {TTGF0P3_LPCAS_FC_OTA (RCX)}")
open(os.path.join(HERE, "TTGF0P3_LPCAS_FC_OTA_rcx.sym"), "w").write(rsym)

if os.path.exists(RCX_IN):
    txt = open(RCX_IN).read()
    rpins = re.search(r"^\.subckt tt_um_rcx (.*)$", txt.replace("\n+", " "), re.M).group(1).split()
    wrap = ["", "* wrapper with the pin order of TTGF0P3_LPCAS_FC_OTA.sym ",
            ".subckt TTGF0P3_LPCAS_FC_OTA_rcx " + " ".join(ORDER),
            "Xrcx " + " ".join(p for p in rpins) + " tt_um_rcx"] + \
           ["* unused pads: 1 Tohm to VGND so that the DC operating point is defined (no effect on the OTA)"] + \
           [f"Rnc{i} {p} VGND 1e12" for i, p in enumerate(rpins) if p not in ORDER] + [".ends", ""]
    head = ("* RC extraction (magic, extresist, coupling caps) of the whole Tiny Tapeout tile\n"
            "* tt_um_LPCAS_TTGF0P3_TP1: OTA core, pad routes and power straps. Devices are nfet_03v3 / pfet_03v3,\n"
            "* one instance per layout unit (m = 1), so the PDK mismatch model gives one random draw per unit.\n")
    open(os.path.join(HERE, "rcx", "TTGF0P3_LPCAS_FC_OTA_rcx.spice"), "w").write(head + txt + "\n".join(wrap))

# ------------------------------------------------------------------ schematic writer
HDR = "v {xschem version=3.4.4 file_version=1.2}\nG {}\nK {}\nV {}\nS {}\nE {}\n"
MODELS = ('C {devices/code_shown.sym} -900 -650 0 0 {name=MODELS only_toplevel=true\nformat="tcleval( @value )"\n'
          'value="\n.include $::180MCU_MODELS/design.ngspice\n.lib $::180MCU_MODELS/sm141064.ngspice typical\n"}\n')


class Sch:
    def __init__(self):
        self.s = [HDR, MODELS]
        self.k = 0

    def add(self, line):
        self.s.append(line + "\n")

    def lab(self, x, y, net, rot=0):
        self.k += 1
        self.add(f"C {{lab_pin.sym}} {x} {y} {rot} 0 {{name=l{self.k} sig_type=std_logic lab={net}}}")

    def two(self, sym, x, y, name, value, n_top, n_bot, extra=""):
        """two-terminal device, vertical, top pin at y-30, bottom pin at y+30"""
        self.add(f"C {{{sym}}} {x} {y} 0 0 {{name={name} value=\"{value}\" {extra}}}")
        self.add(f"N {x} {y - 30} {x} {y - 80} {{lab={n_top}}}")
        self.add(f"N {x} {y + 30} {x} {y + 80} {{lab={n_bot}}}")
        self.lab(x, y - 80, n_top, 2)
        self.lab(x, y + 80, n_bot, 2)

    def dut(self, view, x, y, name, nets):
        sym = "TTGF0P3_LPCAS_FC_OTA_rcx.sym" if view == "rcx" else "TTGF0P3_LPCAS_FC_OTA.sym"
        self.add(f"C {{{sym}}} {x} {y} 0 0 {{name={name}}}")
        for pin, net in nets.items():
            px, py = PIN_XY[pin]
            px, py = x + px, y + py
            if abs(px - x) >= 150:                 # left / right side: horizontal stub, label outward
                ex = px + (80 if px > x else -80)
                self.add(f"N {px} {py} {ex} {py} {{lab={net}}}")
                self.lab(ex, py, net, 2 if px > x else 0)
            else:                                  # top / bottom: vertical stub, label at its end
                ey = py + (-60 if py < y else 60)
                self.add(f"N {px} {py} {px} {ey} {{lab={net}}}")
                self.lab(px, ey, net, 2)

    def text(self, x, y, s, size=0.35):
        self.add(f"T {{{s}}} {x} {y} 0 0 {size} {size} {{}}")

    def code(self, x, y, name, value):
        value = value.replace('"', '\\"')
        self.add(f'C {{devices/code_shown.sym}} {x} {y} 0 0 {{name={name} only_toplevel=true\nvalue="\n{value}\n"}}')

    def save(self, path):
        open(path, "w").write("".join(self.s))


def dut_nets(inp, inn, out, bias="VBIAS"):
    return {"ua[1]": inp, "ua[0]": inn, "ua[2]": bias, "ua[3]": out, "VAPWR": "VDD", "VGND": "0"}


def common(s):
    s.two("vsource.sym", -650, -420, "VDD", "3.3", "VDD", "0")
    s.two("res.sym", -500, -420, "RB", "2Meg", "VDD", "VBIAS", "footprint=1206 device=resistor m=1")


CTRL = {
    "stb": """.options savecurrents
.control
 op
 let idd_uA = -i(VDD) * 1e6
 print idd_uA
 ac dec 50 1 1e8
 let lg = db(v(VOUT))
 let ph = 180 / pi * cph(v(VOUT))
 meas ac A0_dB find lg at=1
 meas ac UGF_Hz when lg=0
 meas ac phase_at_ugf find ph when lg=0
 let PM_deg = 180 + phase_at_ugf
 print PM_deg
 plot lg ph
.endc""",
    "cmrr": """.control
 ac dec 50 1 1e8
 let adm = db(v(VOUT_DM))
 let acm = db(v(VOUT_CM))
 let cmrr = adm - acm
 meas ac CMRR_10Hz_dB find cmrr at=10
 meas ac CMRR_10kHz_dB find cmrr at=1e4
 meas ac CMRR_1MHz_dB find cmrr at=1e6
 plot adm acm cmrr
.endc""",
    "dc_psrr_tran": """.control
 dc VIN 0 3.3 0.01
 let err_mV = 1000 * (v(VOUT) - v(VIN))
 meas dc offset_mV find err_mV at=1.5
 plot v(VOUT) v(VIN)
 plot err_mV ylimit -20 20
 ac dec 20 1 1e8
 let psrr = -db(v(VOUT))
 meas ac PSRR_10Hz_dB find psrr at=10
 meas ac PSRR_1MHz_dB find psrr at=1e6
 plot psrr
 tran 20n 120u
 let sr = deriv(v(VOUT)) / 1e6
 meas tran SR_V_per_us max sr from=20u to=70u
 plot v(VIN) v(VOUT)
.endc""",
    "mc": """.param sw_stat_global = 0
.param sw_stat_mismatch = 1
.control
 let runs = 200
 let r = 0
 let os_mV = vector(200)
 dowhile r < runs
  reset
  op
  let os_mV[r] = 1000 * (v(VOUT) - 1.5)
  let r = r + 1
 end
 let mean_mV = mean(os_mV)
 let sigma_mV = sqrt(mean((os_mV - mean_mV) * (os_mV - mean_mV)))
 print mean_mV sigma_mV
 wrdata tb_ota_mc_offset.txt os_mV
.endc""",
}

NOTE = {
    "stb": "Loop gain: the 1 GH inductor closes the loop at DC (bias point of a unity buffer) and opens it for AC; "
           "the 1 GF capacitor drives the inverting input.",
    "cmrr": "Top: differential gain (loop opened for AC as in the STB bench). Bottom: common-mode gain, both inputs "
            "driven by the same AC source. CMRR = Adm / Acm.",
    "dc_psrr_tran": "Unity buffer, CL = 50 pF. DC: VIN 0 to 3.3 V. PSRR: 1 V AC on VDD. TRAN: 1 V to 2 V step at 20 us.",
    "mc": "Mismatch Monte Carlo (sw_stat_mismatch = 1, global variation off), 200 runs, unity buffer at 1.5 V. "
          "The PDK draws ONE mismatch sample per instance and ignores m, so the schematic view (m = 4, m = 6 ...) "
          "overestimates sigma by about sqrt(m); the RCX view has one instance per unit and is the true figure.",
}


def tb(kind, view):
    s = Sch()
    common(s)
    s.text(-900, -760, f"tb_ota_{kind} ({'RCX, post-layout' if view == 'rcx' else 'schematic'} view)", 0.6)
    s.text(-900, -700, NOTE[kind], 0.25)
    if kind in ("stb", "cmrr"):
        out = "VOUT" if kind == "stb" else "VOUT_DM"
        inn = "VINN" if kind == "stb" else "VINN_DM"
        s.two("vsource.sym", -350, -420, "VIP", "dc 1.5 ac 1", "VICM", "0")
        s.dut(view, 0, -420, "x1", dut_nets("VICM", inn, out))
        s.two("ind.sym", 400, -420, "LF", "1G", out, inn)
        s.two("capa.sym", 560, -420, "CF", "1G", inn, "0", "m=1")
        s.two("capa.sym", 720, -420, "CL", "50p", out, "0", "m=1")
        if kind == "cmrr":
            s.dut(view, 0, 730, "x2", dut_nets("VICM", "VINN_CM", "VOUT_CM"))
            s.two("ind.sym", 400, 730, "LF2", "1G", "VOUT_CM", "VINN_CM")
            s.two("capa.sym", 560, 730, "CF2", "1G", "VINN_CM", "VICM", "m=1")
            s.two("capa.sym", 720, 730, "CL2", "50p", "VOUT_CM", "0", "m=1")
    else:
        val = "dc 1.5 pulse(1 2 20u 10n 10n 100u 200u)" if kind == "dc_psrr_tran" else "1.5"
        s.two("vsource.sym", -350, -420, "VIN", val, "VIN", "0")
        if kind == "dc_psrr_tran":
            s.s = [x.replace('name=VDD value="3.3"', 'name=VDD value="dc 3.3 ac 1"') for x in s.s]
        s.dut(view, 0, -420, "x1", dut_nets("VIN", "VOUT", "VOUT"))
        s.two("capa.sym", 400, -420, "CL", "50p", "VOUT", "0", "m=1")
    s.code(950, -560, "SIM", CTRL[kind])
    s.save(os.path.join(HERE, f"tb_ota_{kind}_{view}.sch"))


for k in CTRL:
    for v in ("sch", "rcx"):
        tb(k, v)
print("testbenches written to", HERE)
