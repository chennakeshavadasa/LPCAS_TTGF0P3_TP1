#!/bin/bash
# usage: run_lvs.sh <dir> <layout.spice> <ref.spice> <cell>
PDK_ROOT=${PDK_ROOT:-/tmp/claude-0/s/734487485359/scratchpad/pdk}
cd "$1" && netgen -batch lvs "$2 $4" "$3 $4" $PDK_ROOT/gf180mcuD/libs.tech/netgen/gf180mcuD_setup.tcl lvs.out < /dev/null > lvs.log 2>&1
tail -5 lvs.out
