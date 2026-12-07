#!/bin/bash
# Full layout flow: generate core + top, magic DRC, GDS, LEF, extraction, netgen LVS, KLayout DRC.
# Outputs are copied to ../mag, ../gds, ../lef. Needs magic, netgen, klayout and PDK_ROOT (gf180mcuD).
set -e
cd "$(dirname "$0")"
B=build
TOP=tt_um_LPCAS_TTGF0P3_TP1
CORE=${TOP}_ota_core
rm -rf $B && mkdir -p $B
cp ../mag/tt_analog_1x2_pgvaa.def $B/
python3 gen_core.py $B
python3 gen_top.py $B
cat > $B/flow.tcl <<TCL
source $CORE.tcl
save $CORE
source $TOP.tcl
writeall force
load $TOP
select top cell
drc euclidean on
drc style drc(full)
drc check
drc catchup
set fo [open top.drc w]
set tot 0
foreach {why boxes} [drc listall why] {
  foreach b \$boxes { set c {}; foreach v \$b {lappend c [expr {\$v*0.005}]}; puts \$fo "\$why | \$c"; incr tot }
}
close \$fo
puts "MAGIC_DRC_TOTAL \$tot"
gds write $TOP.gds
lef write $TOP.lef -hide -pinonly
extract all
ext2spice lvs
ext2spice -o top_lvs.spice
quit -noprompt
TCL
./run_magic.sh $B flow.tcl > $B/magic.log 2>&1
grep MAGIC_DRC_TOTAL $B/magic.log
python3 mkref.py $CORE $B/ref_gen.spice $B/$CORE.json     # device list incl. dummies / decaps
python3 sync_schematic.py $B/ref_gen.spice                  # put them into the schematic + netlist
python3 mkref.py $CORE $B/ref.spice                         # LVS reference = schematic netlist
python3 mkref_top.py $B/ref.spice $B/ref_top.spice
./run_lvs.sh $B top_lvs.spice ref_top.spice $TOP | grep "Final result"
D=${KLAYOUT_DRC:-/tmp/claude-0/s/734487485359/scratchpad/fd_pr/rules/klayout/drc}
(cd $B && klayout -b -r $D/gf180mcu.drc -rd input=$TOP.gds -rd topcell=$TOP -rd report=kl_drc.lyrdb \
  -rd metal_top=11K -rd metal_level=5LM -rd run_mode=deep -rd thr=4 -rd feol=true -rd beol=true \
  -rd offgrid=true > kl_drc.log 2>&1)
echo "KLAYOUT_DRC_TOTAL $(grep -c '<item>' $B/kl_drc.lyrdb || true)"
cp $B/$TOP.mag $B/$CORE.mag ../mag/
cp $B/$TOP.gds ../gds/
cp $B/$TOP.lef ../lef/
