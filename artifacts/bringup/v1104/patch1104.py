# -*- coding: utf-8 -*-
# v1104:
#  1) kl only records one-shot progress checkpoints (n >= 85), ignoring the
#     periodic arm_init paint-time ktok(10/18) calls that overwrote it in v1103.
#  2) report line was full width (1080px) -> last digit clipped at the screen
#     edge (mo0/mo1 unreadable). Drop the settled fields aa/as/md/ar/ac to
#     free width. New line: a p r n m x br kl me mo
ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
src = open(ARM, "r", encoding="utf-8").read()

old = "\t{ extern unsigned int g0245d_cklast; g0245d_cklast = n; }   /* v1103 */\n"
assert src.count(old) == 1, "kl record anchor=%d" % src.count(old)
new = "\t{ extern unsigned int g0245d_cklast; if (n >= 85u) { g0245d_cklast = n; } }   /* v1104 */\n"
src = src.replace(old, new, 1)

blk = ('\t{\n'
       '\t\textern unsigned int g0245d_gst, g0245d_fst;\n'
       '\t\textern unsigned int g0245d_aap, g0245d_aas, g0245d_medn, g0245d_apcls;\n'
       '\t\textern unsigned int g0245d_arn, g0245d_arcls;\n'
       '\t\tp = g0245d_pin_s(p, " aa");\n'
       '\t\tp = g0245d_report_u(p, g0245d_aap);\n'
       '\t\tp = g0245d_pin_s(p, " as");\n'
       '\t\tp = g0245d_report_u(p, g0245d_aas);\n'
       '\t\tp = g0245d_pin_s(p, " md");\n'
       '\t\tp = g0245d_report_u(p, g0245d_medn);\n'
       '\t\tp = g0245d_pin_s(p, " ar");\n'
       '\t\tp = g0245d_report_u(p, g0245d_arn);\n'
       '\t\tp = g0245d_pin_s(p, " ac");\n'
       '\t\tp = g0245d_report_u(p, g0245d_arcls);\n'
       '\t}\n')
c = src.count(blk)
assert c == 1, "aap block anchor=%d" % c
src = src.replace(blk, "", 1)
open(ARM, "w", encoding="utf-8").write(src)
print("PATCH1104 DONE")
