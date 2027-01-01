# -*- coding: utf-8 -*-
# v1103: replace the ck field (g0245d_ckpt max, poisoned by early 250/251)
# with kl = LAST checkpoint number passed to g0245d_ktok(), recorded before
# the v980 mute, i.e. the true furthest point of the boot.
ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"

src = open(ARM, "r", encoding="utf-8").read()
if "g0245d_cklast" in src:
    print("SKIP", ARM)
else:
    old = "G0245D_NOSSP void\ng0245d_ktok(unsigned int n)\n{\n\tif (g0245d_v980_off != 0u) { return; }   /* G0245D_V980 */\n"
    new = ("unsigned int g0245d_cklast;    /* v1103: last checkpoint number handed to g0245d_ktok */\n\n"
           "G0245D_NOSSP void\ng0245d_ktok(unsigned int n)\n{\n"
           "\t{ extern unsigned int g0245d_cklast; g0245d_cklast = n; }   /* v1103 */\n"
           "\tif (g0245d_v980_off != 0u) { return; }   /* G0245D_V980 */\n")
    c = src.count(old)
    assert c == 1, "ktok anchor=%d" % c
    src = src.replace(old, new, 1)

    old2 = ('\t\textern unsigned int g0245d_ckpt;\n'
            '\t\textern unsigned int g0245d_mrn, g0245d_mrerr, g0245d_mrok;\n')
    c = src.count(old2)
    assert c == 1, "ckpt extern anchor=%d" % c
    new2 = ('\t\textern unsigned int g0245d_cklast;\n'
            '\t\textern unsigned int g0245d_mrn, g0245d_mrerr, g0245d_mrok;\n')
    src = src.replace(old2, new2, 1)

    old3 = ('\t\tp = g0245d_pin_s(p, " ck");\n'
            '\t\tp = g0245d_report_u(p, g0245d_ckpt & 0xffu);\n')
    c = src.count(old3)
    assert c == 1, "ck print anchor=%d" % c
    new3 = ('\t\tp = g0245d_pin_s(p, " kl");\n'
            '\t\tp = g0245d_report_u(p, g0245d_cklast & 0xffffu);\n')
    src = src.replace(old3, new3, 1)

    open(ARM, "w", encoding="utf-8").write(src)
    print("patched", ARM)
print("PATCH1103 DONE")
