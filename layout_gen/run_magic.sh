#!/bin/bash
# usage: run_magic.sh <dir> <tcl-script>   (runs magic in batch with the gf180mcuD tech)
PDK_ROOT=${PDK_ROOT:-/tmp/claude-0/s/734487485359/scratchpad/pdk}
cd "$1" && PDK_ROOT=$PDK_ROOT timeout 1800 magic -dnull -noconsole \
  -rcfile $PDK_ROOT/gf180mcuD/libs.tech/magic/gf180mcuD.magicrc "$2" < /dev/null
