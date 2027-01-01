# -*- coding: utf-8 -*-
# v1070: after v1069 gave us the full abort record, also publish the general
# registers of the aborting context into pv[57..87] (marker 0xa0b71070):
#   x0,x1,x2,x3,x4,x8,x9,x19,x20,x21,x22,x23,x24,fp,sp  (64-bit pairs)
# and enlarge g0245d_ud_pv to 128 words.
ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
SLEH = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm64/sleh.c"

src = open(ARM, "r", encoding="utf-8").read()
if "g0245d_ud_pv[128]" in src:
    print("PATCH1070 SKIP arm_init: already applied")
else:
    n = src.count("g0245d_ud_pv[80]")
    assert n >= 1, "no g0245d_ud_pv[80] decl found"
    src = src.replace("g0245d_ud_pv[80]", "g0245d_ud_pv[128]")
    open(ARM, "w", encoding="utf-8").write(src)
    print("PATCH1070 arm_init: pv[80] -> pv[128] in %d decls" % n)

s = open(SLEH, "r", encoding="utf-8").read()
if "0xa0b71070u" in s:
    print("PATCH1070 SKIP sleh: already applied")
    raise SystemExit(0)

anchor = "\t  g0245d_ud_pv[56] = (unsigned int)g0245d_p1_esr;\n"
assert s.count(anchor) == 1, s.count(anchor)

REGS = [
    ("x0", 58), ("x1", 60), ("x2", 62), ("x3", 64), ("x4", 66),
    ("x8", 68), ("x9", 70), ("x19", 72), ("x20", 74), ("x21", 76),
    ("x22", 78), ("x23", 80), ("x24", 82), ("fp", 84), ("sp", 86),
]
lines = ["\t  g0245d_ud_pv[57] = 0xa0b71070u;\n",
         "\t  if (!is_saved_state32(state)) {\n",
         "\t  const arm_saved_state64_t *s64 = const_saved_state64(state);\n"]
for reg, idx in REGS:
    lines.append("\t  g0245d_ud_pv[%d] = (unsigned int)s64->%s;\n" % (idx, reg))
    lines.append("\t  g0245d_ud_pv[%d] = (unsigned int)(s64->%s >> 32);\n" % (idx + 1, reg))
lines.append("\t  }\n")
INS = "".join(lines)

s = s.replace(anchor, anchor + INS)
open(SLEH, "w", encoding="utf-8").write(s)
print("PATCH1070 sleh: registers published at pv[57..87]")
