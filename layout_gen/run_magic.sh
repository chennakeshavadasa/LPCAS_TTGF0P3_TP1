#!/bin/bash
# usage: run_magic.sh <dir> <tcl-script>   (runs magic in batch with the gf180mcuD tech)
PDK_ROOT=${PDK_ROOT:?set PDK_ROOT to the open_pdks root that holds gf180mcuD}
cd "$1" && PDK_ROOT=$PDK_ROOT timeout 1800 magic -dnull -noconsole \
  -rcfile $PDK_ROOT/gf180mcuD/libs.tech/magic/gf180mcuD.magicrc "$2" < /dev/null
