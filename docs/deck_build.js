const pptxgen = require("pptxgenjs");
const { applyTheme } = require(process.env.APPLY_THEME || "./apply_theme.js");

const FIG = require("path").join(__dirname, "figures") + "/";
const OUT = process.argv[2];
const SIZE = {
  "cmp_loopgain.png": [1280, 1120], "cmp_psrr_cmrr.png": [1920, 736], "cmp_dc_tran.png": [2400, 736],
  "cmp_corners.png": [2400, 1500], "mc_offset.png": [2240, 800], "layout_core.png": [1859, 5347],
  "layout_tile.png": [1864, 1720], "xschem/TTGF0P3_LPCAS_FC_OTA.png": [2387, 903],
  "xschem/tb_ota_stb_rcx.png": [2394, 599], "xschem/TTGF0P3_LPCAS_FC_OTA_sym.png": [900, 682],
};
const THEME = {
  name: "OTA GF180", headFontFace: "Cambria", bodyFontFace: "Calibri",
  colors: { dk1: "1B2430", lt1: "FFFFFF", dk2: "16324F", lt2: "EEF2F6", accent1: "257DE0", accent2: "F47230",
            accent3: "00B894", accent4: "F2A600", accent5: "5B6B7C", accent6: "8A96A3", hlink: "257DE0", folHlink: "16324F" },
};

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";            // 13.33 x 7.5 in
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "Folded-cascode OTA in GF180MCU: layout and post-layout verification";
const C = pres.SchemeColor;

pres.defineSlideMaster({
  title: "DARK", background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 2.2, w: 11.7, h: 1.6, fontSize: 40, bold: true,
                                color: C.background1, valign: "bottom" }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.8, y: 4.0, w: 11.7, h: 1.6, fontSize: 18,
                                color: C.background2, valign: "top" }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "CONTENT", background: { color: C.background1 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.5, y: 0.3, w: 12.3, h: 0.85, fontSize: 30, bold: true,
                                color: C.text2, valign: "middle" }, text: "" } },
    { text: { text: "Folded-cascode OTA, GF180MCU, Tiny Tapeout tile tt_um_LPCAS_TTGF0P3_TP1",
              options: { x: 0.5, y: 7.05, w: 9, h: 0.3, fontSize: 10, color: C.accent5 } } },
  ],
  slideNumber: { x: 12.3, y: 7.05, w: 0.6, h: 0.3, fontSize: 10, color: C.accent5, align: "right" },
});

function img(s, f, x, y, w, h, name) {        // fit inside the box, centred
  const [pw, ph] = SIZE[f];
  let iw = w, ih = w * ph / pw;
  if (ih > h) { ih = h; iw = h * pw / ph; }
  s.addImage({ path: FIG + f, x: x + (w - iw) / 2, y: y + (h - ih) / 2, w: iw, h: ih, objectName: name, altText: name });
}
function bullets(s, items, x, y, w, h, size) {
  s.addText(items.map((t, i) => ({ text: t, options: { bullet: true, breakLine: i < items.length - 1 } })),
    { x, y, w, h, fontSize: size || 15, color: C.text1, valign: "top", paraSpaceAfter: 8, isTextBox: true });
}
function card(s, x, y, w, h, big, small, color) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, fill: { color: C.background2 }, line: { color: C.background2 }, rectRadius: 0.1 });
  s.addText(big, { x: x + 0.15, y: y + 0.15, w: w - 0.3, h: h * 0.55, fontSize: 30, bold: true, color: color, fontFace: "Cambria", isTextBox: true, valign: "middle" });
  s.addText(small, { x: x + 0.15, y: y + 0.15 + h * 0.55, w: w - 0.3, h: h * 0.4 - 0.2, fontSize: 13, color: C.text1, isTextBox: true, valign: "top" });
}
function content(section, title) {
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: section });
  s.addText(title, { placeholder: "title" });
  return s;
}

// ------------------------------------------------------------------ 1 title
pres.addSection({ title: "Overview" });
let s = pres.addSlide({ masterName: "DARK", sectionTitle: "Overview" });
s.addText("Folded-cascode OTA in GF180MCU", { placeholder: "title" });
s.addText("New symmetric layout, schematic vs RCX comparison and mismatch Monte Carlo\nTiny Tapeout analog 1x2 tile tt_um_LPCAS_TTGF0P3_TP1",
  { placeholder: "body" });

// ------------------------------------------------------------------ 2 summary
s = content("Overview", "The layout costs nothing in gain, bandwidth or offset");
card(s, 0.5, 1.45, 2.9, 1.9, "79.8 dB", "A0, schematic 79.79 / RCX 79.78 dB", C.accent1);
card(s, 3.6, 1.45, 2.9, 1.9, "381 kHz", "UGF, 381.2 / 380.9 kHz (50 pF load)", C.accent1);
card(s, 6.7, 1.45, 2.9, 1.9, "89.1 deg", "phase margin in RCX (89.35 deg schematic)", C.accent1);
card(s, 9.8, 1.45, 3.0, 1.9, "1.70 mV", "sigma(Vos) in RCX, 200-run mismatch MC (1.59 mV schematic)", C.accent2);
s.addTable([
  [{ text: "Sign-off check", options: { bold: true, color: C.background1, fill: { color: C.text2 } } },
   { text: "Result", options: { bold: true, color: C.background1, fill: { color: C.text2 } } }],
  ["DRC, magic (gf180mcuD, full)", "0 errors"],
  ["DRC, KLayout gf180mcu deck (FEOL, BEOL, off-grid; 568 rules)", "0 errors"],
  ["LVS, netgen, tile vs schematic (dummies included)", "circuits match uniquely"],
  ["Tiny Tapeout GitHub actions (gds, precheck, viewer, docs)", "pass"],
], { x: 0.5, y: 3.7, w: 12.3, colW: [8.3, 4.0], fontSize: 14, color: C.text1, border: { type: "solid", pt: 0.5, color: "D5DCE4" },
     rowH: 0.42, objectName: "signoff table" });
s.addText("Only PSRR and CMRR above about 100 kHz move: 1 MHz PSRR 84.5 to 68.6 dB, CMRR 91.3 to 73.7 dB.",
  { x: 0.5, y: 6.25, w: 12.3, h: 0.5, fontSize: 14, italic: true, color: C.text2, isTextBox: true });
s.addNotes("All results at VDD 3.3 V, 2 Meg bias resistor, CL 50 pF, VICM 1.5 V, 27 C.");

// ------------------------------------------------------------------ 3 circuit
pres.addSection({ title: "Design and layout" });
s = content("Design and layout", "Circuit: NMOS-input folded cascode with self-biased cascodes");
img(s, "xschem/TTGF0P3_LPCAS_FC_OTA.png", 0.5, 1.3, 8.9, 4.6, "OTA schematic");
img(s, "xschem/TTGF0P3_LPCAS_FC_OTA_sym.png", 9.7, 1.3, 3.1, 2.4, "OTA symbol");
bullets(s, ["Input pair M16/M11: 4 x 8.5/1 um", "PMOS sources M7/M8: 6 x 8/1 um",
            "M1/M2 and M5/M6 split into 2 units each so they can be interdigitated (results unchanged at all corners)",
            "Symbol now has only the 6 used pins"], 9.6, 3.85, 3.3, 3.1, 13);

// ------------------------------------------------------------------ 4 floorplan
s = content("Design and layout", "Floorplan: common-centroid pairs, one device orientation");
img(s, "layout_core.png", 0.4, 1.2, 2.3, 5.8, "core layout");
s.addTable([
  [{ text: "Row (top to bottom)", options: { bold: true, color: C.background1, fill: { color: C.text2 } } },
   { text: "Placement", options: { bold: true, color: C.background1, fill: { color: C.text2 } } }],
  ["PMOS bias", "D M12 M15 M17 M18 D"],
  ["PMOS sources M7/M8 (2 rows)", "D M8 M7 M7 M8 M8 M7 D\nD M7 M8 M8 M7 M7 M8 D"],
  ["PMOS cascodes M5/M6", "D M6 M5 M5 M6 D"],
  ["Input pair M16/M11 (2 rows)", "D M16 M11 M11 M16 D\nD M11 M16 M16 M11 D"],
  ["NMOS cascodes M1/M2", "D M1 M2 M2 M1 D"],
  ["Sinks M3/M4, tail M10 (3 rows)", "D M10 M10 M14 M10 M10 D\nD M10 M3 M9 M4 M10 D\nD M10 M10 x M10 M10 D"],
  ["NMOS bias", "D M19 M20 M21 D"],
], { x: 3.0, y: 1.3, w: 9.8, colW: [3.9, 5.9], fontSize: 13, color: C.text1, border: { type: "solid", pt: 0.5, color: "D5DCE4" },
     objectName: "floorplan table" });
s.addText("D = dummy. Core 32 x 116 um. Fill dummies (Vgs = 0) fill each row to the common width.",
  { x: 3.0, y: 6.35, w: 9.8, h: 0.5, fontSize: 13, italic: true, color: C.accent5, isTextBox: true });

// ------------------------------------------------------------------ 5 tile and rules
s = content("Design and layout", "Placement in the tile keeps the two input routes identical");
img(s, "layout_tile.png", 0.4, 1.2, 6.6, 5.7, "tile layout");
bullets(s, [
  "Core centred exactly between the ua[1] and ua[0] pads: mirrored input routes, same length, layers and vias",
  "Every row and every signal bus symmetric about the core's centre line (metal3 tracks in mirrored pairs)",
  "All units single-gate, source left, drain right, gate vertical: no mirrored device",
  "Guard rings: p-tap around NMOS, n-tap around PMOS; dummies at every row end",
  "Power on metal3 buses over the rings, strapped to the tile's metal4 stripes",
  "Metal4 artwork, DRC clean and floating: lab, institute and author names with an op-amp logo; the Sri Rudram dedication to Lord Shiva in Devanagari",
  "Generated by script (layout_gen/), which also runs DRC, LVS and writes the dummies into the schematic",
], 7.3, 1.35, 5.6, 5.5, 14);

// ------------------------------------------------------------------ 6 loop gain
pres.addSection({ title: "Schematic vs RCX" });
s = content("Schematic vs RCX", "Loop gain: the curves overlay; phase margin drops by 0.3 deg");
img(s, "cmp_loopgain.png", 0.4, 1.2, 6.6, 5.8, "loop gain plot");
s.addTable([
  [{ text: "Typical", options: { bold: true, color: C.background1, fill: { color: C.text2 } } },
   { text: "Schematic", options: { bold: true, color: C.background1, fill: { color: C.text2 } } },
   { text: "RCX", options: { bold: true, color: C.background1, fill: { color: C.text2 } } }],
  ["A0 (dB)", "79.79", "79.78"], ["UGF (kHz)", "381.2", "380.9"], ["PM (deg)", "89.35", "89.06"],
  ["IDD (uA)", "18.754", "18.752"], ["Swing (V)", "0.42 to 3.21", "0.42 to 3.21"], ["Offset at 1.5 V (mV)", "0.114", "0.111"],
  ["Settling to 10 mV (us)", "5.24", "5.23"],
], { x: 7.3, y: 1.4, w: 5.5, colW: [2.5, 1.5, 1.5], fontSize: 14, color: C.text1, border: { type: "solid", pt: 0.5, color: "D5DCE4" },
     objectName: "loop gain table" });
s.addText("RCX: magic full RC extraction of the whole tile, so pad routes and power straps are included.",
  { x: 7.3, y: 5.4, w: 5.5, h: 0.9, fontSize: 13, italic: true, color: C.accent5, isTextBox: true });

// ------------------------------------------------------------------ 7 PSRR CMRR
s = content("Schematic vs RCX", "PSRR and CMRR are the only metrics the parasitics move");
img(s, "cmp_psrr_cmrr.png", 0.4, 1.2, 12.5, 4.0, "PSRR and CMRR plot");
bullets(s, [
  "Identical up to about 100 kHz: PSRR 78.1 dB and CMRR 97.4 dB at 10 Hz in both views",
  "At 1 MHz: PSRR 84.5 to 68.6 dB, CMRR 91.3 to 73.7 dB",
  "PSRR: the ripple currents of the two halves cancel less well because wiring loads ip_rhs_dr (31.2 fF) more than ip_lhs_dr (28.4 fF) and vbp_diode (27.7 fF); VDD coupling itself changes it by under 1 dB",
  "CMRR: left/right asymmetry of input and folding-node coupling; equalising the mirrored pairs gives 84.6 dB at 1 MHz",
], 0.5, 5.3, 12.3, 1.7, 14);

// ------------------------------------------------------------------ 8 DC and transient
s = content("Schematic vs RCX", "DC transfer, offset and step response agree");
img(s, "cmp_dc_tran.png", 0.4, 1.2, 12.5, 3.85, "DC and transient plot");
bullets(s, [
  "Output swing 0.42 V to 3.21 V (within 10 mV of the input) in both views; systematic offset 0.114 mV",
  "Slew rate 10 % to 90 %: 0.214 V/us in both. The +12 % in the max dV/dt figure comes from the first 20 ns of edge feedthrough, not from the slewing itself",
  "Settling to 10 mV after a 1 V step: 5.24 us schematic, 5.23 us RCX",
], 0.5, 5.2, 12.3, 1.8, 14);

// ------------------------------------------------------------------ 9 corners
s = content("Schematic vs RCX", "All five process corners: schematic and RCX stay together");
img(s, "cmp_corners.png", 0.4, 1.15, 12.5, 5.85, "corner dot plot");

// ------------------------------------------------------------------ 10 MC
pres.addSection({ title: "Mismatch" });
s = content("Mismatch", "Random offset: sigma 1.6 mV, from input pair and PMOS sources");
img(s, "mc_offset.png", 0.4, 1.2, 12.5, 4.47, "Monte Carlo plot");
bullets(s, [
  "PDK Pelgrom model on every unit (A_VT 7.15 / 6.66 mV um, A_beta 0.70 / 0.28 % um), 200 runs, typical: sigma 1.59 mV schematic, 1.70 mV RCX",
  "Earlier 3.55 mV: the PDK subcircuit draws one random value per instance and ignores m, so an m = 4 or 6 device mismatches as one device. Recomputed that way: exactly 3.55 mV",
  "To reduce it further: longer M7/M8 (L = 3 to 4 um) and a larger input pair",
], 0.5, 5.7, 12.3, 1.35, 13);

// ------------------------------------------------------------------ 11 reliability
pres.addSection({ title: "Reliability" });
s = content("Reliability", "SOA, EM and IR checks pass with wide margin");
card(s, 0.5, 1.45, 3.0, 1.9, "3.40 V", "max voltage across any device, limit 3.63 V, 45 PVT points x 2 views", C.accent1);
card(s, 3.7, 1.45, 3.0, 1.9, "5.3 %", "worst wire current 8.2 uA vs min-width metal1 EM limit (4.5 % of one via)", C.accent2);
card(s, 6.9, 1.45, 3.0, 1.9, "0.42 mV", "worst IR drop (VGND); VAPWR 0.33 mV; ff, 3.6 V, 125 C", C.accent1);
card(s, 10.1, 1.45, 2.7, 1.9, "0", "SOA violations, schematic and RCX", C.accent2);
bullets(s, [
  "SOA asserts: every device, 5 corners x VDD 3.0 / 3.3 / 3.6 V x -40 / 27 / 125 C, operating point and a 0.5 to 3.0 V step at 3.6 V; output stays inside the rails",
  "EM: current through each of the 372 extracted wire resistors (RCX, ff, 3.6 V, 125 C) compared with 0.67 mA/um at 125 C (design manual 14.3) and 0.18 mA per via",
  "Saturation: every signal device saturated at all 45 points; smallest margin 15 mV for the M3/M4 sinks at fs, 3.0 V, 125 C. M15/M17/M19/M20 are the stacked bias devices and sit in triode by design",
  "Row-end fill dummies have gate, drain, source and body on their rail (Vgs = 0): no device sees VDD across its gate oxide",
], 0.5, 3.65, 12.3, 3.3, 15);

// ------------------------------------------------------------------ 12 testbenches
pres.addSection({ title: "Reproduce" });
s = content("Reproduce", "Every result reruns in xschem, schematic or RCX view");
img(s, "xschem/tb_ota_stb_rcx.png", 0.4, 1.2, 12.5, 3.1, "STB testbench screenshot");
s.addTable([
  [{ text: "SCH/XSCHEM_TB", options: { bold: true, color: C.background1, fill: { color: C.text2 } } },
   { text: "Measures", options: { bold: true, color: C.background1, fill: { color: C.text2 } } }],
  ["tb_ota_stb_{sch,rcx}", "loop gain: A0, UGF, PM, supply current"],
  ["tb_ota_cmrr_{sch,rcx}", "differential and common-mode gain, CMRR, in one AC run"],
  ["tb_ota_dc_psrr_tran_{sch,rcx}", "unity buffer: DC transfer and offset, PSRR, 1 V step"],
  ["tb_ota_mc_{sch,rcx}", "mismatch Monte Carlo of the offset, 200 runs"],
], { x: 0.5, y: 4.45, w: 12.3, colW: [4.3, 8.0], fontSize: 13, color: C.text1, border: { type: "solid", pt: 0.5, color: "D5DCE4" },
     objectName: "testbench table" });
s.addText("Needs xschem, ngspice 42 or later and an open_pdks gf180mcuD install (PDK_ROOT). Full write-up: docs/post_layout_verification.md",
  { x: 0.5, y: 6.55, w: 12.3, h: 0.45, fontSize: 13, italic: true, color: C.accent5, isTextBox: true });

// ------------------------------------------------------------------ 13 close
s = pres.addSlide({ masterName: "DARK", sectionTitle: "Reproduce" });
s.addText("Layout is sign-off clean and matches the schematic", { placeholder: "title" });
s.addText("Next, if wanted: shield the folding nodes for high-frequency PSRR and CMRR; lengthen M7/M8 to cut the offset below 1 mV",
  { placeholder: "body" });

(async () => {
  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("wrote", OUT);
})();
