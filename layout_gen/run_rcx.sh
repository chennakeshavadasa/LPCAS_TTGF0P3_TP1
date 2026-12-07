#!/bin/bash
# Full RC extraction (resistance, coupling capacitance) of the whole tile -> build/pex/tt_um_rcx.spice
# Run after build.sh. Needs magic and PDK_ROOT (gf180mcuD).
set -e
cd "$(dirname "$0")"
mkdir -p build/pex && cp build/*.mag build/pex/
cat > build/pex/rcx.tcl <<'TCL'
load tt_um_LPCAS_TTGF0P3_TP1
flatten tt_um_rcx
load tt_um_rcx
select top cell
extract do resistance
extract do capacitance
extract do coupling
extract do adjust
extract all
ext2sim labels on
ext2sim
extresist tolerance 10
extresist all
ext2spice lvs
ext2spice cthresh 0
ext2spice extresist on
ext2spice -o tt_um_rcx.spice
quit -noprompt
TCL
./run_magic.sh build/pex rcx.tcl > build/pex/rcx.log 2>&1
grep -c "^X" build/pex/tt_um_rcx.spice
