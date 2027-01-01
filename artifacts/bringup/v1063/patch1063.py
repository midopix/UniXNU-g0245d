# -*- coding: utf-8 -*-
# v1063: the v1060 QMP (USB3 SS PHY) payload, replayed on top of the v1060
# OOB fix (d3o2 loop back to 36).  v1060's silence was the widened d3o2
# loop (data abort), not the QMP MMIO: v1062 proved 900E comes back with
# the loop fixed.  So now retry the real thing: QMP serdes/tx/rx/pcs
# tables + pipe/aux clk + resets, then SS connect + 15x DSTS/GEVNTCOUNT.
ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
P1060 = "<win-home>/UniWork/<session>/UniWorkSpace/IM/.tmp/patch1060.py"
src = open(ARM, "r", encoding="utf-8").read()

if "v1063:" in src:
    print("PATCH1063 SKIP: already applied")
    raise SystemExit(0)

# 1) lift the QMP block text out of patch1060.py
t = open(P1060, "r", encoding="utf-8").read()
s = t[t.index("NEW = ("):t.index("src = src[:a] + NEW")]
ns = {}
exec(s, ns)
NEW = ns["NEW"]
assert "0xc0de1060u" in NEW
NEW = NEW.replace("0xc0de1060u", "0xc0de1063u")
NEW = NEW.replace("\t/* v1060: bring up the USB3 SS PHY",
                  "\t/* v1063: QMP SS PHY init (v1060 payload + OOB fix)")

# 2) replace the v1061/v1062 GCC-only block
a = src.find("\t/* v1062: v1061 payload + d3o2 OOB fix (v1060) */")
if a < 0:
    a = src.find("\t/* v1061: GCC-only SS PHY clock/reset bring-up")
end_anchor = "\t\tg0245d_ud_sw[47] = d3[0xc200 / 4];\n\t}\n"
b = src.find(end_anchor)
assert a > 0 and b > a, "anchors a=%d b=%d" % (a, b)
end = b + len(end_anchor)

src = src[:a] + NEW + src[end:]
open(ARM, "w", encoding="utf-8").write(src)
print("PATCH1063 OK: QMP SS PHY tables restored (tag 0xc0de1063), d3o2 loop stays 36")
