v {xschem version=3.4.4 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {devices/code_shown.sym} -900 -650 0 0 {name=MODELS only_toplevel=true
format="tcleval( @value )"
value="
.include $::180MCU_MODELS/design.ngspice
.lib $::180MCU_MODELS/sm141064.ngspice typical
"}
C {vsource.sym} -650 -420 0 0 {name=VDD value="3.3" }
N -650 -450 -650 -500 {lab=VDD}
N -650 -390 -650 -340 {lab=0}
C {lab_pin.sym} -650 -500 2 0 {name=l1 sig_type=std_logic lab=VDD}
C {lab_pin.sym} -650 -340 2 0 {name=l2 sig_type=std_logic lab=0}
C {res.sym} -500 -420 0 0 {name=RB value="2Meg" footprint=1206 device=resistor m=1}
N -500 -450 -500 -500 {lab=VDD}
N -500 -390 -500 -340 {lab=VBIAS}
C {lab_pin.sym} -500 -500 2 0 {name=l3 sig_type=std_logic lab=VDD}
C {lab_pin.sym} -500 -340 2 0 {name=l4 sig_type=std_logic lab=VBIAS}
T {tb_ota_cmrr (RCX, post-layout view)} -900 -760 0 0 0.6 0.6 {}
T {Top: differential gain (loop opened for AC as in the STB bench). Bottom: common-mode gain, both inputs driven by the same AC source. CMRR = Adm / Acm.} -900 -700 0 0 0.25 0.25 {}
C {vsource.sym} -350 -420 0 0 {name=VIP value="dc 1.5 ac 1" }
N -350 -450 -350 -500 {lab=VICM}
N -350 -390 -350 -340 {lab=0}
C {lab_pin.sym} -350 -500 2 0 {name=l5 sig_type=std_logic lab=VICM}
C {lab_pin.sym} -350 -340 2 0 {name=l6 sig_type=std_logic lab=0}
C {TTGF0P3_LPCAS_FC_OTA_rcx.sym} 0 0 0 0 {name=x1}
N 150 -450.0 230 -450.0 {lab=VICM}
C {lab_pin.sym} 230 -450.0 2 0 {name=l7 sig_type=std_logic lab=VICM}
N 150 -430.0 230 -430.0 {lab=VINN_DM}
C {lab_pin.sym} 230 -430.0 2 0 {name=l8 sig_type=std_logic lab=VINN_DM}
N 150 -470.0 230 -470.0 {lab=VBIAS}
C {lab_pin.sym} 230 -470.0 2 0 {name=l9 sig_type=std_logic lab=VBIAS}
N 150 -490.0 230 -490.0 {lab=VOUT_DM}
C {lab_pin.sym} 230 -490.0 2 0 {name=l10 sig_type=std_logic lab=VOUT_DM}
N 150 -510.0 230 -510.0 {lab=VDD}
C {lab_pin.sym} 230 -510.0 2 0 {name=l11 sig_type=std_logic lab=VDD}
N 150 510.0 230 510.0 {lab=VDD}
C {lab_pin.sym} 230 510.0 2 0 {name=l12 sig_type=std_logic lab=VDD}
N 150 -410.0 230 -410.0 {lab=0}
C {lab_pin.sym} 230 -410.0 2 0 {name=l13 sig_type=std_logic lab=0}
C {ind.sym} 400 -420 0 0 {name=LF value="1G" }
N 400 -450 400 -500 {lab=VOUT_DM}
N 400 -390 400 -340 {lab=VINN_DM}
C {lab_pin.sym} 400 -500 2 0 {name=l14 sig_type=std_logic lab=VOUT_DM}
C {lab_pin.sym} 400 -340 2 0 {name=l15 sig_type=std_logic lab=VINN_DM}
C {capa.sym} 560 -420 0 0 {name=CF value="1G" m=1}
N 560 -450 560 -500 {lab=VINN_DM}
N 560 -390 560 -340 {lab=0}
C {lab_pin.sym} 560 -500 2 0 {name=l16 sig_type=std_logic lab=VINN_DM}
C {lab_pin.sym} 560 -340 2 0 {name=l17 sig_type=std_logic lab=0}
C {capa.sym} 720 -420 0 0 {name=CL value="50p" m=1}
N 720 -450 720 -500 {lab=VOUT_DM}
N 720 -390 720 -340 {lab=0}
C {lab_pin.sym} 720 -500 2 0 {name=l18 sig_type=std_logic lab=VOUT_DM}
C {lab_pin.sym} 720 -340 2 0 {name=l19 sig_type=std_logic lab=0}
C {TTGF0P3_LPCAS_FC_OTA_rcx.sym} 0 1150 0 0 {name=x2}
N 150 700.0 230 700.0 {lab=VICM}
C {lab_pin.sym} 230 700.0 2 0 {name=l20 sig_type=std_logic lab=VICM}
N 150 720.0 230 720.0 {lab=VINN_CM}
C {lab_pin.sym} 230 720.0 2 0 {name=l21 sig_type=std_logic lab=VINN_CM}
N 150 680.0 230 680.0 {lab=VBIAS}
C {lab_pin.sym} 230 680.0 2 0 {name=l22 sig_type=std_logic lab=VBIAS}
N 150 660.0 230 660.0 {lab=VOUT_CM}
C {lab_pin.sym} 230 660.0 2 0 {name=l23 sig_type=std_logic lab=VOUT_CM}
N 150 640.0 230 640.0 {lab=VDD}
C {lab_pin.sym} 230 640.0 2 0 {name=l24 sig_type=std_logic lab=VDD}
N 150 1660.0 230 1660.0 {lab=VDD}
C {lab_pin.sym} 230 1660.0 2 0 {name=l25 sig_type=std_logic lab=VDD}
N 150 740.0 230 740.0 {lab=0}
C {lab_pin.sym} 230 740.0 2 0 {name=l26 sig_type=std_logic lab=0}
C {ind.sym} 400 730 0 0 {name=LF2 value="1G" }
N 400 700 400 650 {lab=VOUT_CM}
N 400 760 400 810 {lab=VINN_CM}
C {lab_pin.sym} 400 650 2 0 {name=l27 sig_type=std_logic lab=VOUT_CM}
C {lab_pin.sym} 400 810 2 0 {name=l28 sig_type=std_logic lab=VINN_CM}
C {capa.sym} 560 730 0 0 {name=CF2 value="1G" m=1}
N 560 700 560 650 {lab=VINN_CM}
N 560 760 560 810 {lab=VICM}
C {lab_pin.sym} 560 650 2 0 {name=l29 sig_type=std_logic lab=VINN_CM}
C {lab_pin.sym} 560 810 2 0 {name=l30 sig_type=std_logic lab=VICM}
C {capa.sym} 720 730 0 0 {name=CL2 value="50p" m=1}
N 720 700 720 650 {lab=VOUT_CM}
N 720 760 720 810 {lab=0}
C {lab_pin.sym} 720 650 2 0 {name=l31 sig_type=std_logic lab=VOUT_CM}
C {lab_pin.sym} 720 810 2 0 {name=l32 sig_type=std_logic lab=0}
C {devices/code_shown.sym} 950 -560 0 0 {name=SIM only_toplevel=true
value="
.control
 ac dec 50 1 1e8
 let adm = db(v(VOUT_DM))
 let acm = db(v(VOUT_CM))
 let cmrr = adm - acm
 meas ac CMRR_10Hz_dB find cmrr at=10
 meas ac CMRR_10kHz_dB find cmrr at=1e4
 meas ac CMRR_1MHz_dB find cmrr at=1e6
 plot adm acm cmrr
.endc
"}
