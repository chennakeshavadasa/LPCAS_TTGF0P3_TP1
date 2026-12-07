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
C {vsource.sym} -650 -420 0 0 {name=VDD value="dc 3.3 ac 1" }
N -650 -450 -650 -500 {lab=VDD}
N -650 -390 -650 -340 {lab=0}
C {lab_pin.sym} -650 -500 2 0 {name=l1 sig_type=std_logic lab=VDD}
C {lab_pin.sym} -650 -340 2 0 {name=l2 sig_type=std_logic lab=0}
C {res.sym} -500 -420 0 0 {name=RB value="2Meg" footprint=1206 device=resistor m=1}
N -500 -450 -500 -500 {lab=VDD}
N -500 -390 -500 -340 {lab=VBIAS}
C {lab_pin.sym} -500 -500 2 0 {name=l3 sig_type=std_logic lab=VDD}
C {lab_pin.sym} -500 -340 2 0 {name=l4 sig_type=std_logic lab=VBIAS}
T {tb_ota_dc_psrr_tran (RCX, post-layout view)} -900 -760 0 0 0.6 0.6 {}
T {Unity buffer, CL = 50 pF. DC: VIN 0 to 3.3 V. PSRR: 1 V AC on VDD. TRAN: 1 V to 2 V step at 20 us.} -900 -700 0 0 0.25 0.25 {}
C {vsource.sym} -350 -420 0 0 {name=VIN value="dc 1.5 pulse(1 2 20u 10n 10n 100u 200u)" }
N -350 -450 -350 -500 {lab=VIN}
N -350 -390 -350 -340 {lab=0}
C {lab_pin.sym} -350 -500 2 0 {name=l5 sig_type=std_logic lab=VIN}
C {lab_pin.sym} -350 -340 2 0 {name=l6 sig_type=std_logic lab=0}
C {TTGF0P3_LPCAS_FC_OTA_rcx.sym} 0 0 0 0 {name=x1}
N 150 -450.0 230 -450.0 {lab=VIN}
C {lab_pin.sym} 230 -450.0 2 0 {name=l7 sig_type=std_logic lab=VIN}
N 150 -430.0 230 -430.0 {lab=VOUT}
C {lab_pin.sym} 230 -430.0 2 0 {name=l8 sig_type=std_logic lab=VOUT}
N 150 -470.0 230 -470.0 {lab=VBIAS}
C {lab_pin.sym} 230 -470.0 2 0 {name=l9 sig_type=std_logic lab=VBIAS}
N 150 -490.0 230 -490.0 {lab=VOUT}
C {lab_pin.sym} 230 -490.0 2 0 {name=l10 sig_type=std_logic lab=VOUT}
N 150 -510.0 230 -510.0 {lab=VDD}
C {lab_pin.sym} 230 -510.0 2 0 {name=l11 sig_type=std_logic lab=VDD}
N 150 510.0 230 510.0 {lab=VDD}
C {lab_pin.sym} 230 510.0 2 0 {name=l12 sig_type=std_logic lab=VDD}
N 150 -410.0 230 -410.0 {lab=0}
C {lab_pin.sym} 230 -410.0 2 0 {name=l13 sig_type=std_logic lab=0}
C {capa.sym} 400 -420 0 0 {name=CL value="50p" m=1}
N 400 -450 400 -500 {lab=VOUT}
N 400 -390 400 -340 {lab=0}
C {lab_pin.sym} 400 -500 2 0 {name=l14 sig_type=std_logic lab=VOUT}
C {lab_pin.sym} 400 -340 2 0 {name=l15 sig_type=std_logic lab=0}
C {devices/code_shown.sym} 950 -560 0 0 {name=SIM only_toplevel=true
value="
.control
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
.endc
"}
