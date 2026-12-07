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
T {tb_ota_stb (RCX, post-layout view)} -900 -760 0 0 0.6 0.6 {}
T {Loop gain: the 1 GH inductor closes the loop at DC (bias point of a unity buffer) and opens it for AC; the 1 GF capacitor drives the inverting input.} -900 -700 0 0 0.25 0.25 {}
C {vsource.sym} -350 -420 0 0 {name=VIP value="dc 1.5 ac 1" }
N -350 -450 -350 -500 {lab=VICM}
N -350 -390 -350 -340 {lab=0}
C {lab_pin.sym} -350 -500 2 0 {name=l5 sig_type=std_logic lab=VICM}
C {lab_pin.sym} -350 -340 2 0 {name=l6 sig_type=std_logic lab=0}
C {TTGF0P3_LPCAS_FC_OTA_rcx.sym} 0 0 0 0 {name=x1}
N 150 -450.0 230 -450.0 {lab=VICM}
C {lab_pin.sym} 230 -450.0 2 0 {name=l7 sig_type=std_logic lab=VICM}
N 150 -430.0 230 -430.0 {lab=VINN}
C {lab_pin.sym} 230 -430.0 2 0 {name=l8 sig_type=std_logic lab=VINN}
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
C {ind.sym} 400 -420 0 0 {name=LF value="1G" }
N 400 -450 400 -500 {lab=VOUT}
N 400 -390 400 -340 {lab=VINN}
C {lab_pin.sym} 400 -500 2 0 {name=l14 sig_type=std_logic lab=VOUT}
C {lab_pin.sym} 400 -340 2 0 {name=l15 sig_type=std_logic lab=VINN}
C {capa.sym} 560 -420 0 0 {name=CF value="1G" m=1}
N 560 -450 560 -500 {lab=VINN}
N 560 -390 560 -340 {lab=0}
C {lab_pin.sym} 560 -500 2 0 {name=l16 sig_type=std_logic lab=VINN}
C {lab_pin.sym} 560 -340 2 0 {name=l17 sig_type=std_logic lab=0}
C {capa.sym} 720 -420 0 0 {name=CL value="50p" m=1}
N 720 -450 720 -500 {lab=VOUT}
N 720 -390 720 -340 {lab=0}
C {lab_pin.sym} 720 -500 2 0 {name=l18 sig_type=std_logic lab=VOUT}
C {lab_pin.sym} 720 -340 2 0 {name=l19 sig_type=std_logic lab=0}
C {devices/code_shown.sym} 950 -560 0 0 {name=SIM only_toplevel=true
value="
.options savecurrents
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
.endc
"}
