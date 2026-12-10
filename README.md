![](../../workflows/gds/badge.svg) ![](../../workflows/docs/badge.svg)

<!--
# Tiny Tapeout Analog Project Template

- [Read the documentation for project](docs/info.md)

## What is Tiny Tapeout?

Tiny Tapeout is an educational project that aims to make it easier and cheaper than ever to get your digital designs manufactured on a real chip.

To learn more and get started, visit https://tinytapeout.com.
-->

# LPCAS_TTGF0P3_TP1: low-power folded-cascode OTA in GF180MCU

LPCAS_TTGF0P3_TP1 is a low-power folded-cascode operational transconductance amplifier (OTA) in the GF180MCU-D
3.3 V process, built as a Tiny Tapeout analog 1x2 tile (`tt_um_LPCAS_TTGF0P3_TP1`). It is optimised for
low-current operation with a wide input common-mode range and output swing, for use as a general-purpose
building block (buffers, filters, DAC buffers, sensor interfaces).

Lab website: https://sites.google.com/iitgn.ac.in/madhav-pathak

| Typical (VDD 3.3 V, 2 MOhm bias, CL 50 pF, 27 C) | Schematic | Post-layout (RCX) |
|---|---|---|
| DC gain | 79.8 dB | 79.8 dB |
| Unity-gain frequency | 381 kHz | 381 kHz |
| Phase margin (unity buffer) | 89.3 deg | 89.1 deg |
| Supply current | 18.75 uA | 18.75 uA |
| Output swing (unity buffer) | 0.42 to 3.21 V | 0.42 to 3.21 V |
| Random offset sigma, 200-run Monte Carlo | 1.59 mV | 1.70 mV |
| PSRR at 10 Hz / 1 MHz | 78.1 / 84.5 dB | 78.1 / 68.6 dB |
| CMRR at 10 Hz / 1 MHz | 97.4 / 91.3 dB | 97.4 / 73.7 dB |
| Slew rate / settling to 10 mV (1 V step) | 0.26 V/us / 5.24 us | 0.29 V/us / 5.23 us |

Sign-off status: DRC clean (magic and KLayout), LVS match, all Tiny Tapeout GitHub actions (gds, precheck, viewer,
docs) pass, SOA / EM / IR checks pass at every corner.

---

### People involved

| Name | Institution | Email |
| :--- | :--- | :--- |
| [**Pranay Arvind Patil**](https://www.linkedin.com/in/pranay-arvind-patil/) | IIT Gandhinagar | [pranay.patil@iitgn.ac.in](mailto:pranay.patil@iitgn.ac.in) |
| [**Nithin Purushothama**](https://www.linkedin.com/in/nithin-purushothama-70664727b/) | IIT Gandhinagar | [nithinpurushothama@gmail.com](mailto:nithinpurushothama@gmail.com) |
| [**Prof. Madhav Pathak**](https://iitgn.ac.in/faculty/ee/fac-madhav) | IIT Gandhinagar | [madhav.pathak@iitgn.ac.in](mailto:madhav.pathak@iitgn.ac.in) |

---

## Contents

1. [Pinout and usage](#1-pinout-and-usage)
2. [Circuit](#2-circuit)
3. [Layout](#3-layout)
4. [Physical verification](#4-physical-verification)
5. [Post-layout verification: schematic vs RCX](#5-post-layout-verification-schematic-vs-rcx)
6. [Mismatch Monte Carlo](#6-mismatch-monte-carlo)
7. [Reliability: SOA, EM and IR](#7-reliability-soa-em-and-ir)
8. [Reproducing the results](#8-reproducing-the-results)
9. [Repository structure](#9-repository-structure)
10. [Documents](#10-documents)

---

## 1. Pinout and usage

<img width="360" alt="OTA symbol" src="docs/figures/xschem/TTGF0P3_LPCAS_FC_OTA_sym.png" align="right" />

| Pin | Name | Description |
|---|---|---|
| ua[0] | VINN | inverting input |
| ua[1] | VINP | non-inverting input |
| ua[2] | VBIAS | bias: connect a resistor to VDD (2 MOhm nominal) |
| ua[3] | VOUT | output |
| VAPWR | VDD | 3.3 V analog supply |
| VGND | GND | ground |

* **Bias:** 2 MOhm from VDD to VBIAS gives 18.75 uA total. 1 MOhm roughly doubles the current (more bandwidth and
  slew rate); 500 kOhm is the maximum recommended. Never leave VBIAS floating.
* **Load:** stable up to about 50 pF (the load capacitor is the compensation capacitor).
* **First test:** unity buffer (VINN tied to VOUT, signal on VINP). Expect a gain of 1, no ringing, 0.42 to
  3.21 V output range.
* The datasheet [docs/info.md](docs/info.md) lists more test setups (inverting and non-inverting amplifiers,
  comparator, PSRR, CMRR, temperature sweep) and application circuits.

<br clear="right">

---

## 2. Circuit

<img alt="OTA schematic" src="docs/figures/xschem/TTGF0P3_LPCAS_FC_OTA.png" />

NMOS-input folded cascode with self-biased (low-voltage) cascode bias. One external resistor sets every current.

| Role | Devices | W/L, units |
|---|---|---|
| NMOS input pair | M11 (VINN), M16 (VINP) | 8.5/1 um, 4 units each |
| Tail current source (x10 of the reference) | M10 | 2/3 um, 10 units |
| PMOS current sources at the folding nodes, also the output mirror | M7, M8 | 8/1 um, 6 units each |
| PMOS cascodes | M5, M6 | 1.5/0.3 um, 2 units each |
| NMOS cascodes | M1, M2 | 2/1 um, 2 units each |
| NMOS current sinks | M3, M4 | 2/3 um |
| Reference diode (VBIAS) | M9 | 2/3 um |
| Cascode bias generators (VBIASCP, VBIASCN) | M12, M14, M15, M17, M18, M19, M20, M21 | |

How it works:

* The input pair converts VINP - VINN into two signal currents, which fold into the PMOS sources M7/M8.
* The folded currents run through the PMOS cascodes M5/M6 into the NMOS cascodes M1/M2 and the sinks M3/M4.
* M7/M8 take their gate from the left-hand branch (`vbp_diode`), so they also act as a cascoded current mirror:
  the output is single-ended and uses the full transconductance of the pair.
* With two cascoded stacks at the output, one stage gives about 80 dB. The output node is the only
  high-impedance node, so the load capacitor sets the dominant pole: 89 deg phase margin with 50 pF.

#### Circuit diagram (xschem) 

<img width="1920" height="898" alt="TTGF0P3_LPCAS_FC_OTA" src="https://github.com/user-attachments/assets/aeb6fc26-683b-4cb5-b855-a58dbbf8db5d" />

----

#### Pre-layout testbench setup

1. DC, TRAN, PSRR Testbench Setup
   <img width="1920" height="898" alt="tb_TTGF0P3_LPCAS_FC_OTA_DC_PSRR_TRAN" src="https://github.com/user-attachments/assets/421510f0-5b1d-4f41-b28a-822e4c9b8218" />

2. Stability Testbench Setup
   
   <img width="1920" height="898" alt="tb_TTGF0P3_LPCAS_FC_OTA_STB" src="https://github.com/user-attachments/assets/da8995f3-3aa6-4881-9a02-6401ad4ac221" />
   
3. Monte Carlo Testbench Setup
   
   <img width="1920" height="898" alt="tb_TTGF0P3_LPCAS_FC_OTA_MC" src="https://github.com/user-attachments/assets/af6d18bc-d118-4242-ab1d-ac204d95ea24" />

---

#### Pre-layout results (schematic, original testbenches) 

1. **Stability Plots**:
   
<img width="974" height="1147" alt="IEEE_STB" src="https://github.com/user-attachments/assets/a9aff87c-b539-458d-9d5e-fc5e6ac0e275" />


2. **Transient Swing**:

<img width="968" height="1033" alt="IEEE_TRAN" src="https://github.com/user-attachments/assets/6c5e8cbb-0ba8-4e54-bafb-d5e4af76f1d1" />


3. **PSRR**:
   
<img width="943" height="755" alt="IEEE_PSRR" src="https://github.com/user-attachments/assets/cd0346d2-ea47-4daa-a185-0844edfb88d8" />


4. **DC Input/output Swing in Unity Buffer Configuration**:
   
<img width="937" height="1033" alt="IEEE_DC" src="https://github.com/user-attachments/assets/01be5019-0b2d-4290-8149-c9de49692be7" />


5. **Monte Carlo Simulation(Offset)**
   
<img width="1920" height="1440" alt="offset_monte_carlo_histogram_mv" src="https://github.com/user-attachments/assets/4c4a3ecf-d432-436c-93e2-3f392e8a3fd9" />

---

## 3. Layout

The layout is generated by script ([layout_gen/](layout_gen)), so it is regular, symmetric and reproducible.

<img width="520" alt="Tiny Tapeout tile" src="docs/figures/layout_tile.png" />

* **Tile:** the OTA core (32 um x 116 um) sits exactly between the ua[1] and ua[0] pads, so the two input routes
  have the same length, layers and vias.
* **Power:** metal3 buses over the guard rings, strapped to the tile's metal4 VAPWR / VGND stripes.
* **Artwork:** the lab, institute and author names, an op-amp logo and a frame, drawn in floating metal4 in the
  free area above the core (`layout_gen/art.py`). The pixel font has a bridge square on every diagonal pixel
  contact, so the artwork is DRC clean, and it sits more than 8 um from every circuit net.
* **Shloka:** left of the core, the dedication to Lord Shiva from the Sri Rudram in Devanagari, also floating
  metal4 (`layout_gen/make_shloka.py` shapes the text and cleans the bitmap for DRC: 0.35 um pixels, no
  corner-only contacts, no sub-minimum islands or holes):

  > ॐ नमस्ते अस्तु भगवन् विश्वेश्वराय महादेवाय त्र्यम्बकाय त्रिपुरान्तकाय त्रिकाग्निकालाय कालाग्निरुद्राय नीलकण्ठाय मृत्युञ्जयाय सर्वेश्वराय सदाशिवाय श्रीमन्महादेवाय नमः ॥

<img width="520" alt="Tile artwork" src="docs/figures/layout_art.png" />

<img width="300" alt="OTA core layout" src="docs/figures/layout_core.png" align="right" />

| Row (top to bottom) | Placement (D = dummy) |
|---|---|
| PMOS bias | D M12 M15 M17 M18 D |
| PMOS sources M7/M8 (2 rows) | D M8 M7 M7 M8 M8 M7 D<br>D M7 M8 M8 M7 M7 M8 D |
| PMOS cascodes M5/M6 | D M6 M5 M5 M6 D |
| Input pair M16/M11 (2 rows) | D M16 M11 M11 M16 D<br>D M11 M16 M16 M11 D |
| NMOS cascodes M1/M2 | D M1 M2 M2 M1 D |
| Sinks M3/M4, tail M10 (3 rows) | D M10 M10 M14 M10 M10 D<br>D M10 M3 M9 M4 M10 D<br>D M10 M10 x M10 M10 D |
| NMOS bias | D M19 M20 M21 D |

Matching rules:

* **Multipliers, not fingers.** Every transistor is made of identical single-gate units (W per unit as in the
  table in section 2).
* **One orientation.** All units are drawn from one template: vertical gate, source left, drain right, gate
  contact on top. No mirrored devices.
* **Common centroid.** Matched devices are interleaved (ABBA / BAAB over two rows) so that linear gradients cancel.
  Signal buses run in mirrored metal3 pairs about the centre line.
* **Dummies.** Every row ends in a dummy. Fill dummies widen each row to the common width. Every dummy has its gate,
  drain, source and body on its own rail (Vgs = 0), so no gate oxide carries the supply voltage.
* **Guard rings.** p-tap around the NMOS rows, n-tap around the PMOS rows.

<br clear="right">

---

## 4. Physical verification

| Check | Tool | Result |
|---|---|---|
| DRC, full rule set | magic (gf180mcuD, `drc(full)`) | 0 errors |
| DRC, foundry deck (FEOL, BEOL, off-grid) | KLayout `gf180mcu.drc` | 0 errors |
| LVS, tile against the schematic (dummies included) | netgen | circuits match uniquely |
| Tiny Tapeout flow | GitHub actions: gds, precheck, viewer, docs | pass |

The layout dummies are written back into the xschem schematic ([SCH/XSCHEM/TTGF0P3_LPCAS_FC_OTA.sch](SCH/XSCHEM/TTGF0P3_LPCAS_FC_OTA.sch)),
so LVS compares the layout against the schematic itself.

---

## 5. Post-layout verification: schematic vs RCX

"RCX" is a full resistance and coupling-capacitance extraction of the whole tile with magic (pad routes, power
straps and guard rings included), simulated with ngspice in the same benches as the schematic.

**Loop gain.** The curves overlay; the phase margin drops by 0.3 deg.

<img width="560" alt="loop gain" src="docs/figures/cmp_loopgain.png" />

**PSRR and CMRR.** Identical up to about 100 kHz. Above it, coupling between signal wires and the small left/right
imbalance of the folding-node capacitance lower both at 1 MHz (PSRR 84.5 to 68.6 dB, CMRR 91.3 to 73.7 dB).
Both stay above 65 dB over the whole band.

<img alt="PSRR and CMRR" src="docs/figures/cmp_psrr_cmrr.png" />

**DC transfer, offset and step response** of the unity buffer agree.

<img alt="DC and transient" src="docs/figures/cmp_dc_tran.png" />

**All five process corners** (filled circles schematic, open squares RCX):

<img alt="corners" src="docs/figures/cmp_corners.png" />

<details>
<summary>Full table, five corners</summary>

| Metric | typical sch | typical RCX | ff sch | ff RCX | ss sch | ss RCX | fs sch | fs RCX | sf sch | sf RCX |
|---|---|---|---|---|---|---|---|---|---|---|
| A0 (dB) | 79.79 | 79.78 | 79.18 | 79.18 | 80.18 | 80.18 | 80.6 | 80.6 | 78.86 | 78.86 |
| UGF (kHz) | 381.2 | 380.9 | 405 | 404.7 | 358.2 | 357.9 | 397.4 | 397.2 | 365.1 | 364.9 |
| phase margin (deg) | 89.35 | 89.06 | 89.35 | 89.07 | 89.34 | 89.06 | 89.33 | 89.03 | 89.36 | 89.09 |
| supply current (uA) | 18.75 | 18.75 | 19.68 | 19.68 | 17.85 | 17.84 | 19.37 | 19.37 | 18.14 | 18.14 |
| PSRR @ 10 Hz (dB) | 78.11 | 78.11 | 76.81 | 76.82 | 79.07 | 79.08 | 79.44 | 79.44 | 76.65 | 76.66 |
| PSRR @ 1 MHz (dB) | 84.52 | 68.63 | 84.93 | 69 | 83.41 | 68.27 | 85.69 | 68.8 | 83.41 | 68.46 |
| CMRR @ 10 Hz (dB) | 97.37 | 97.38 | 96.85 | 96.86 | 98 | 98.01 | 99.83 | 99.84 | 95 | 95.01 |
| CMRR @ 1 MHz (dB) | 91.29 | 73.66 | 93.36 | 74.25 | 89.46 | 73.07 | 91.31 | 73.98 | 91.5 | 73.35 |
| systematic offset @ 1.5 V (mV) | 0.1136 | 0.1114 | 0.1444 | 0.1444 | 0.09108 | 0.09111 | 0.0907 | 0.09073 | 0.1433 | 0.1433 |
| swing low end (V) | 0.42 | 0.42 | 0.33 | 0.33 | 0.52 | 0.52 | 0.34 | 0.34 | 0.5 | 0.5 |
| swing high end (V) | 3.21 | 3.21 | 3.21 | 3.21 | 3.21 | 3.21 | 3.21 | 3.21 | 3.22 | 3.21 |
| slew rate (V/us) | 0.26 | 0.2902 | 0.2679 | 0.2989 | 0.252 | 0.2822 | 0.2672 | 0.2979 | 0.2535 | 0.2831 |
| CMRR @ 10 kHz (dB) | 97.37 | 97.28 | 96.85 | 96.79 | 98.01 | 97.88 | 99.84 | 99.68 | 95 | 94.95 |
| settling to 10 mV (us) | 5.241 | 5.231 | 5.022 | 5.01 | 5.472 | 5.472 | 5.026 | 5.031 | 5.46 | 5.449 |

</details>

---

## 6. Mismatch Monte Carlo

200 runs, typical corner, with the PDK Pelgrom mismatch model applied to every unit transistor (A_VT = 7.15 mV um
NMOS, 6.66 mV um PMOS; A_beta = 0.70 % um NMOS, 0.28 % um PMOS).

<img alt="Monte Carlo offset" src="docs/figures/mc_offset.png" />

* sigma(Vos) = 1.59 mV (schematic), 1.70 mV (RCX); a sensitivity analysis predicts 1.67 mV. 3 sigma is about 5 mV.
* The input pair (0.94 mV each) and the PMOS sources M7/M8 (0.67 mV each) set the offset. Longer M7/M8 and a larger
  input pair would reduce it.
* The PDK's `nfet_03v3` / `pfet_03v3` subcircuits draw one random value per instance and ignore m, which gives
  about 3.6 mV for the schematic view in xschem. In silicon every unit mismatches independently, as in the RCX
  netlist, so 1.6 to 1.7 mV is the expected figure.

---

## 7. Reliability: SOA, EM and IR

| Check | Condition | Result |
|---|---|---|
| SOA assert: max voltage between any two terminals of any device (limit 3.63 V, design manual 14.1) | 5 corners x VDD 3.0 / 3.3 / 3.6 V x -40 / 27 / 125 C, schematic and RCX | 3.40 V, 0 violations |
| Output range in a 0.5 to 3.0 V step | ff, 3.6 V, 125 C | within the rails |
| EM: current in each of the 372 extracted wire resistors vs a minimum-width metal1 wire (0.67 mA/um at 125 C) and one via (0.18 mA) | RCX, ff, 3.6 V, 125 C | worst 8.2 uA: 5.3 % of the metal limit, 4.5 % of a via |
| IR drop from the pins | RCX, ff, 3.6 V, 125 C | VDD 0.33 mV, GND 0.42 mV |
| Saturation of the signal path (Vds - Vdsat) | all 45 PVT points | all saturated; smallest margin 15 mV (M3/M4 at fs, 3.0 V, 125 C) |

M15, M17, M19 and M20 are the stacked cascode-bias devices and sit in triode by design.

---

## 8. Reproducing the results

### Tools

magic 8.3, netgen, KLayout, ngspice 42 or later, xschem 3.4, Python 3 with numpy and matplotlib, and an open_pdks
install of gf180mcuD.

```bash
export PDK_ROOT=/path/to/open_pdks/share/pdk        # holds gf180mcuD/
export PDK=gf180mcuD
export GF180_MODELS=$PDK_ROOT/gf180mcuD/libs.tech/ngspice     # or the gf180mcu_fd_pr models/ngspice directory
export KLAYOUT_DRC=$PDK_ROOT/gf180mcuD/libs.tech/klayout/drc  # directory with gf180mcu.drc (optional)
```

### Layout, DRC, LVS

```bash
cd layout_gen
./build.sh      # core + tile, magic DRC, GDS, LEF, extraction, netgen LVS, KLayout DRC
                # prints MAGIC_DRC_TOTAL, the LVS final result and KLAYOUT_DRC_TOTAL
                # writes ../mag, ../gds, ../lef and the dummies into the schematic
./run_rcx.sh    # full RC extraction of the tile -> build/pex/tt_um_rcx.spice
```

### Simulations (ngspice, batch)

```bash
cd layout_gen/sim
python3 pex_compare.py     # schematic vs RCX, 5 corners: loop gain, PSRR, CMRR, DC, transient
python3 plot_compare.py    # figures and table -> docs/figures/cmp_*
python3 mc_mismatch.py     # 200-run mismatch Monte Carlo, schematic and RCX, plus sensitivity analysis
python3 plot_mc.py         # -> docs/figures/mc_offset.png
python3 checks.py          # SOA asserts (45 PVT points), saturation, transient rails, EM and IR
```

Results are written to `layout_gen/build/{sim,mc,checks}`; the committed copies are in [docs/results](docs/results).

### xschem testbenches

```bash
cd SCH/XSCHEM_TB
xschem tb_ota_stb_rcx.sch      # open, then Netlist and Simulate
```

| Testbench (`_sch` or `_rcx`) | Measures |
|---|---|
| `tb_ota_stb` | loop gain: A0, UGF, phase margin, supply current |
| `tb_ota_cmrr` | differential and common-mode gain, CMRR in one AC run |
| `tb_ota_dc_psrr_tran` | unity buffer: DC transfer and offset, PSRR, 1 V step |
| `tb_ota_mc` | mismatch Monte Carlo of the offset, 200 runs |

The `_rcx` benches use the extracted netlist [SCH/XSCHEM_TB/rcx](SCH/XSCHEM_TB/rcx) through the symbol
`TTGF0P3_LPCAS_FC_OTA_rcx.sym`; `gen_tbs.py` regenerates all of them.

<img alt="STB testbench, RCX view" src="docs/figures/xschem/tb_ota_stb_rcx.png" />

---

## 9. Repository structure

| Path | Content |
|---|---|
| `SCH/XSCHEM` | OTA schematic and symbol (with layout dummies), original testbenches |
| `SCH/XSCHEM_TB` | schematic and RCX testbenches, extracted netlist, xschemrc |
| `SCH/XSCHEM_SCH/SPICE_SCH` | schematic netlist (LVS reference) |
| `SCH/PLOTS` | pre-layout result plots |
| `layout_gen` | layout generator, DRC / LVS / RCX scripts ([README](layout_gen/README.md)) |
| `layout_gen/sim` | post-layout, Monte Carlo and reliability simulation scripts |
| `mag`, `gds`, `lef` | Tiny Tapeout deliverables: magic views, GDS, LEF |
| `docs/info.md` | Tiny Tapeout datasheet |
| `docs/post_layout_verification.md` | full write-up of the layout and verification |
| `docs/figures`, `docs/results` | figures and raw results (JSON) |
| `info.yaml`, `src/project.v` | Tiny Tapeout project description and blackbox |

---

## 10. Documents

* Datasheet: [docs/info.md](docs/info.md)
* Layout and post-layout verification write-up: [docs/post_layout_verification.md](docs/post_layout_verification.md)
* Slides: [docs/OTA_layout_sch_vs_rcx.pdf](docs/OTA_layout_sch_vs_rcx.pdf) ([pptx](docs/OTA_layout_sch_vs_rcx.pptx))
* Tiny Tapeout analog specifications: https://tinytapeout.com/specs/analog/
