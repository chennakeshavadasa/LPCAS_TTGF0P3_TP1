"""Top-level LVS reference: the core reference with the tile pin names."""
import re, sys
s = open(sys.argv[1]).read()
s = s.replace(".subckt tt_um_LPCAS_TTGF0P3_TP1_ota_core vinp vinn vbias vout VAPWR VGND",
              ".subckt tt_um_LPCAS_TTGF0P3_TP1 ua[1] ua[0] ua[2] ua[3] VAPWR VGND")
for a, b in {"vinp": "ua[1]", "vinn": "ua[0]", "vbias": "ua[2]", "vout": "ua[3]"}.items():
    s = re.sub(r"(?<=\s)%s(?=\s)" % a, b, s)
open(sys.argv[2], "w").write(s)
