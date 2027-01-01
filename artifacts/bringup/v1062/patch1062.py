# -*- coding: utf-8 -*-
# v1062: fix the v1060 regression -- the patch widened BOTH "nk < 36u" loops
# to 64, but d3o2[] only has 36 entries: nd[180+nk] = d3[d3o2[nk]/4] read
# garbage rodata offsets 36..63 (data abort -> no 900E).  Restore 36 for the
# d3o2 loop only (keep the 64-word sw[] copy).  Payload unchanged: GCC-only
# SS PHY clk/reset (v1061 content), SS connect + 15x DSTS/GEVNTCOUNT.
ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
src = open(ARM, "r", encoding="utf-8").read()

if "v1062:" in src:
    print("PATCH1062 SKIP: already applied")
    raise SystemExit(0)

OLD = ("\t\t\tfor (nk = 0u; nk < 64u; nk++) {\n"
       "\t\t\t\tnd[180u + nk] = d3[d3o2[nk] / 4u];\n")
NEW = ("\t\t\tfor (nk = 0u; nk < 36u; nk++) {\n"
       "\t\t\t\tnd[180u + nk] = d3[d3o2[nk] / 4u];\n")
n = src.count(OLD)
assert n == 1, "d3o2 loop count %d" % n
src = src.replace(OLD, NEW)

# tag the payload so the RATS snapshot tells v1062 apart from v1061
OLD2 = "\t\tg0245d_ud_sw[0] = 0xc0de1061u;\n"
assert src.count(OLD2) == 1, "sw0 count %d" % src.count(OLD2)
src = src.replace(OLD2, "\t\tg0245d_ud_sw[0] = 0xc0de1062u;\n")
src = src.replace("\t/* v1061: GCC-only SS PHY clock/reset bring-up",
                  "\t/* v1062: v1061 payload + d3o2 OOB fix (v1060) */\n\t/* v1061: GCC-only SS PHY clock/reset bring-up", 1)

open(ARM, "w", encoding="utf-8").write(src)
print("PATCH1062 OK: d3o2 loop back to 36, sw[] stays 64, tag 0xc0de1062")
