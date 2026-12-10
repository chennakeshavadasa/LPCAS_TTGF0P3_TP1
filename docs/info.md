<!---

This file is used to generate your project datasheet. Please fill in the information below and delete any unused
sections.

You can also include images in this folder and reference them in the markdown. Each image must be less than
512 kb in size, and the combined size of all images must be less than 1 MB.
-->

# TTGF0P3_LPCAS_FC_OTA

## Overview

TTGF0P3_LPCAS_FC_OTA is a low-power folded-cascode operational transconductance amplifier (OTA) in the GF180MCU
(gf180mcuD) 3.3 V process, placed in a Tiny Tapeout analog 1x2 tile (`tt_um_LPCAS_TTGF0P3_TP1`). It draws about
19 uA from 3.3 V, has about 80 dB of DC gain, and is stable as a unity-gain buffer with a 50 pF load (89 deg
phase margin, 381 kHz unity-gain frequency). Its output swings from about 0.4 V to 3.2 V.

### Key features

- NMOS-input folded cascode with self-biased (low-voltage) cascode bias
- 18.75 uA supply current (typical, 2 MOhm bias resistor)
- 79.8 dB DC gain, 381 kHz unity-gain frequency, 89 deg phase margin with 50 pF load
- Output swing 0.42 V to 3.21 V (unity buffer, typical)
- Random input offset sigma 1.7 mV (post-layout Monte Carlo, 200 runs)
- Single-ended output, bias current set by one external resistor
- Common-centroid, interdigitated layout; verified post-layout (RCX) against the schematic at all corners

## Specifications (simulated)

Unity-gain buffer, VDD = 3.3 V, 2 MOhm from VDD to VBIAS, CL = 50 pF, 27 C. "RCX" is the full parasitic RC
extraction of the whole tile, pad routes included.

| Parameter | Schematic | Post-layout (RCX) | RCX over the 5 corners (tt/ff/ss/fs/sf) |
|---|---|---|---|
| DC gain A0 | 79.8 dB | 79.8 dB | 78.9 to 80.6 dB |
| Unity-gain frequency | 381 kHz | 381 kHz | 358 to 405 kHz |
| Phase margin | 89.3 deg | 89.1 deg | 89.0 to 89.1 deg |
| Supply current | 18.75 uA | 18.75 uA | 17.8 to 19.7 uA |
| Output swing | 0.42 to 3.21 V | 0.42 to 3.21 V | low end 0.33 to 0.52 V |
| Systematic offset | 0.11 mV | 0.11 mV | 0.09 to 0.14 mV |
| Random offset sigma (Monte Carlo, 200 runs) | 1.59 mV | 1.70 mV | typical only |
| PSRR at 10 Hz / 1 MHz | 78.1 / 84.5 dB | 78.1 / 68.6 dB | |
| CMRR at 10 Hz / 1 MHz | 97.4 / 91.3 dB | 97.4 / 73.7 dB | |
| Slew rate (1 V step) | 0.26 V/us | 0.29 V/us | |
| Settling to 10 mV (1 V step) | 5.24 us | 5.23 us | |

---

# Architecture and circuit operation

![Schematic](figures/datasheet/schematic.png)

## Folded-cascode topology

| Role | Devices | Size (W/L, units) |
|---|---|---|
| NMOS input pair | M11 (VINN), M16 (VINP) | 8.5/1 um, 4 units each |
| Tail current source | M10 | 2/3 um, 10 units |
| PMOS current sources (folding nodes), also the output mirror | M7, M8 | 8/1 um, 6 units each |
| PMOS cascodes | M5, M6 | 1.5/0.3 um, 2 units each |
| NMOS cascodes | M1, M2 | 2/1 um, 2 units each |
| NMOS current sinks | M3, M4 | 2/3 um |
| Bias: reference diode and cascode-bias generators | M9, M12, M14, M15, M17 to M21 | |

### Input stage

The NMOS differential pair M11/M16 converts the voltage difference between VINP and VINN into two signal
currents. The pair is biased by the tail source M10, which mirrors the reference current set at VBIAS by ten.

### Folded branch

The drain currents of the input pair are folded into the PMOS sources M7/M8 and pass through the PMOS cascodes
M5/M6 into the NMOS cascodes M1/M2 and the sinks M3/M4. Folding keeps the input common-mode level independent
of the output stage and leaves more headroom than a telescopic cascode.

### Differential to single-ended conversion

The gates of M7/M8 are driven from the left-hand branch (node `vbp_diode`), so M7/M8 form a cascoded current
mirror: the two folded currents are combined at VOUT, which gives a single-ended output and the full
transconductance of the pair.

### Cascode bias

VBIASCP and VBIASCN are generated on chip from the same reference by stacked low-voltage cascode bias devices.
Only one external component is needed.

### Gain and compensation

The output resistance of the two cascoded stacks gives about 80 dB in one stage. The load capacitor is the
compensation capacitor: the OTA has a single dominant pole at VOUT, which is why it is stable with large
capacitive loads (89 deg phase margin with 50 pF).

## Bias network

Connect a resistor between VDD and VBIAS (ua[2]). The current into the diode M9 is the reference for every
current in the OTA.

| Bias resistor | Effect |
|---|---|
| 2 MOhm | nominal operation, 18.75 uA total supply current |
| 1 MOhm | about twice the current: higher bandwidth and slew rate |
| 500 kOhm | maximum recommended bias current |

A larger bias current gives a higher bandwidth and slew rate and a higher power consumption.

---

# Pin description

![Symbol](figures/datasheet/symbol.png)

| Pin | Name | Description |
|---|---|---|
| ua[0] | VINN | Inverting input |
| ua[1] | VINP | Non-inverting input |
| ua[2] | VBIAS | External bias resistor connection (resistor to VDD) |
| ua[3] | VOUT | OTA output |
| VAPWR | VDD | 3.3 V analog supply |
| VGND | GND | ground |

---

# Layout

![Tile layout](figures/datasheet/layout_tile.png)

The OTA core is 32 um x 116 um, centred between the ua[0] and ua[1] pads so that the two input routes have the
same length, layers and vias. Every transistor is built from unit devices (multipliers, no fingers), all in the
same orientation (single gate, source left, drain right).

<img src="figures/datasheet/layout_core.png" width="250" alt="OTA core layout" align="right">

| Row (top to bottom) | Placement (D = dummy) |
|---|---|
| PMOS bias | D M12 M15 M17 M18 D |
| PMOS sources M7/M8 (2 rows) | D M8 M7 M7 M8 M8 M7 D / D M7 M8 M8 M7 M7 M8 D |
| PMOS cascodes M5/M6 | D M6 M5 M5 M6 D |
| Input pair M16/M11 (2 rows) | D M16 M11 M11 M16 D / D M11 M16 M16 M11 D |
| NMOS cascodes M1/M2 | D M1 M2 M2 M1 D |
| Sinks M3/M4, tail M10 (3 rows) | D M10 M10 M14 M10 M10 D / D M10 M3 M9 M4 M10 D / D M10 M10 x M10 M10 D |
| NMOS bias | D M19 M20 M21 D |

- Matched pairs are common-centroid (ABBA / BAAB) and interdigitated.
- Each row ends in dummies; fill dummies bring every row to the same width. All dummies have gate, drain, source
  and body on their own rail (Vgs = 0), so no gate oxide sees the supply.
- Guard rings: p-tap around the NMOS rows, n-tap around the PMOS rows.
- Power runs on metal3 buses over the rings, strapped to the tile's metal4 stripes.
- The free area above the core carries the lab, institute and author names in metal4 (DRC clean, floating, more
  than 8 um from the circuit).
- Left of the core, the dedication to Lord Shiva from the Sri Rudram ("Om namaste astu bhagavan
  vishveshvaraya ...") is written in Devanagari in metal4 (see the figure below).

![Tile artwork](figures/datasheet/layout_art.png)
- The layout is produced by a script (`layout_gen/`), which also runs DRC and LVS.

<br clear="right">

---

# Verification

| Check | Result |
|---|---|
| DRC, magic (gf180mcuD, full) | 0 errors |
| DRC, KLayout gf180mcu deck (FEOL, BEOL, off-grid) | 0 errors |
| LVS, netgen, tile vs schematic with dummies | circuits match uniquely |
| Tiny Tapeout GitHub actions (gds, precheck, viewer, docs) | pass |
| SOA: max voltage across any two terminals, 5 corners x 3.0/3.3/3.6 V x -40/27/125 C | 3.40 V (limit 3.63 V), 0 violations |
| Electromigration: current in each of the 372 extracted wire resistors, ff, 3.6 V, 125 C | worst 8.2 uA, 5.3 % of the minimum-width metal1 limit |
| IR drop from the pins, ff, 3.6 V, 125 C | VDD 0.33 mV, GND 0.42 mV |
| Saturation of the signal path at all 45 PVT points | all saturated (smallest margin 15 mV, M3/M4 at fs, 3.0 V, 125 C) |

## Schematic vs post-layout

The loop gain of the schematic and the extracted layout overlay; the phase margin drops by 0.3 deg.

![Loop gain](figures/datasheet/loopgain.png)

PSRR and CMRR agree up to about 100 kHz. Above it, the coupling capacitance between signal wires and the small
left/right imbalance of the folding-node capacitance lower them at 1 MHz (PSRR 84.5 to 68.6 dB, CMRR 91.3 to
73.7 dB). Both remain above 65 dB over the whole band.

![PSRR and CMRR](figures/datasheet/psrr_cmrr.png)

DC transfer, offset and the 1 V step response of the unity buffer are identical in both views.

![DC and transient](figures/datasheet/dc_tran.png)

## Mismatch

200-run Monte Carlo with the PDK mismatch model on every unit transistor: sigma(Vos) = 1.59 mV (schematic) and
1.70 mV (RCX), so 3 sigma is about 5 mV. The input pair (0.94 mV each) and the PMOS sources M7/M8 (0.67 mV each)
set the offset.

![Monte Carlo offset](figures/datasheet/mc_offset.png)

The complete write-up, the presentation (`docs/OTA_layout_sch_vs_rcx.pdf`) and runnable xschem testbenches for
the schematic and the extracted view (`SCH/XSCHEM_TB`) are in the project repository.

---

# How to test

## Power supply

| Parameter | Value |
|---|---|
| VDD | 3.3 V |
| GND | 0 V |

## Typical connections

Connect a 2 MOhm resistor between VDD and VBIAS:

```text
VDD
 |
[2 MOhm]
 |
VBIAS (ua[2])
```

The OTA is stable for capacitive loads up to about 50 pF; on the board, about 20 pF of external capacitance plus
about 30 pF of probe and pad parasitics gives CL = 50 pF.

### Do not

- Short VOUT directly to GND or VDD
- Leave VBIAS floating
- Apply input voltages outside the supply rails

### Recommended

- Set current limits on laboratory SMUs
- Start with a 2 MOhm bias resistor
- Check the supply current (about 19 uA) before any measurement

## Basic functional tests

### 1. Voltage follower (buffer)

```text
VINP = input signal
VINN = VOUT
```

Expected: gain of 1, a clean step response without ringing, settling to 10 mV in about 5 us after a 1 V step,
slew rate about 0.29 V/us.

### 2. Inverting amplifier

```text
           Rf
VOUT <----/\/\----+
                  |
                 VINN ---- Rin ---- VIN
VINP = mid-supply (e.g. 1.5 V)
```

Gain: A_v = -Rf / Rin

### 3. Non-inverting amplifier

Gain: A_v = 1 + Rf / Rg. Useful for sensor signal conditioning and analog front ends.

### 4. Comparator

Open loop:

```text
VINP > VINN  ->  VOUT rises
VINP < VINN  ->  VOUT falls
```

Useful for offset measurement (expected sigma about 1.7 mV across parts).

## Characterization

| Test | Setup | Expected (typical) |
|---|---|---|
| Open-loop gain and dominant pole | open loop with a large DC feedback loop | 79.8 dB, UGF 381 kHz |
| Unity-gain stability | follower, step input | 89 deg phase margin, no ringing |
| Common-mode sweep | VINP = VINN swept | input range and output limits |
| Output swing | follower, slow input sweep | 0.42 V to 3.21 V |
| Offset | follower at 1.5 V, several parts | sigma about 1.7 mV |
| PSRR | follower, ripple on VDD | 78 dB at 10 Hz, 69 dB at 1 MHz |
| CMRR | Ad / Acm | 97 dB at 10 Hz, 74 dB at 1 MHz |
| Temperature sweep | -40, 25, 85, 125 C | offset, gain and bandwidth drift |
| Noise | follower, spectrum analyzer | input-referred noise density |

---

# Application examples

The OTA can be the active element of many analog circuits:

- **Filters:** active low-pass (anti-aliasing, sensor conditioning, audio), high-pass (DC removal), band-pass and
  state-variable filters
- **Data converters:** R-2R DAC output buffer, SAR ADC front-end and capacitive DAC driver
- **Sensor interfaces:** temperature, resistive, photodiode and capacitive sensors; current-to-voltage
  converters for photodiodes and electrochemical sensors
- **Signal conditioning:** instrumentation amplifiers, differential-to-single-ended conversion
- **Peak and envelope detectors:** AM demodulation, signal monitoring
- **Integrators and differentiators:** analog computation, PID controllers, sigma-delta loops, edge detection
- **Oscillators:** Wien bridge, quadrature and relaxation oscillators

---

# Typical operating conditions

| Parameter | Typical value |
|---|---|
| Supply voltage | 3.3 V |
| Bias resistor | 2 MOhm |
| Current consumption | 18.75 uA |
| Capacitive load | up to 50 pF |
| Output swing | 0.42 V to 3.21 V |
| Unity-gain frequency | 381 kHz (50 pF) |
| Topology | folded-cascode OTA, single-ended output |

---

# Authors

- Nithin Purushothama
- Pranay Patil
- LPCAS Group, IIT Gandhinagar

This OTA is intended as a reusable low-power analog building block for educational, research, and mixed-signal
integrated circuit design projects.
