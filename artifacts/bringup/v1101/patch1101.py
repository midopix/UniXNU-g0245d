# -*- coding: utf-8 -*-
# v1101: v1100 readouts
#   f05: a p49 r48 n10402 m8 x0 sg3 sf0 aa0 as3 md13 ap1 br54 la1
#   f10: a p95 r70 n11640 m8 x0 sg3 sf0 aa1 as3 md13 ap4 br1361 la1
#   -> at the end of the burst p=95 r=70 (same as v1099's frozen state),
#      ap4 = last AppleAPFS startCandidate was AppleAPFSVolume (started ok),
#      br jumped 54 -> 1361 (disk reads are happening again), x still 0.
# v1101: drop 'sf' (always 0), add
#   ar = count of registerService calls whose class starts with AppleAPFS
#   ac = code of the last such class: 1 ContainerScheme 2 Container 3 Media
#        4 Volume 5 Snapshot 9 other, +10 if the name contains BSDClient
import re
ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"

src = open(ARM, "r", encoding="utf-8").read()
if "g0245d_arn" in src:
    print("SKIP", ARM)
else:
    m = re.search(r"^(unsigned int g0245d_apcls;[^\n]*)\n", src, re.M)
    assert m, "apcls decl anchor missing"
    new = (m.group(1) + "\n"
           "unsigned int g0245d_arn;              /* v1101: AppleAPFS* registerService count */\n"
           "unsigned int g0245d_arcls;            /* v1101: last AppleAPFS* registered class code (+10 if BSDClient) */\n")
    src = src[:m.start()] + new + src[m.end():]

    old2 = "\tif (cls == 0) { return; }\n\tif (cls[0]=='I' && cls[1]=='O' && cls[2]=='M' && cls[3]=='e'\n"
    new2 = ("\tif (cls == 0) { return; }\n"
            "\tif (cls[0]=='A' && cls[1]=='p' && cls[2]=='p' && cls[3]=='l' && cls[4]=='e' && cls[5]=='A') {\n"
            "\t\tunsigned int ac;\n"
            "\t\tg0245d_arn++;\n"
            "\t\tif (cls[9]=='C') { ac = (cls[18]=='S') ? 1u : 2u; }\n"
            "\t\telse if (cls[9]=='M') { ac = 3u; }\n"
            "\t\telse if (cls[9]=='V') { ac = 4u; }\n"
            "\t\telse if (cls[9]=='S') { ac = 5u; }\n"
            "\t\telse { ac = 9u; }\n"
            "\t\tif (g0245d_str_has(cls, \"BSDClient\")) { ac += 10u; }\n"
            "\t\tg0245d_arcls = ac;\n"
            "\t}\n"
            "\tif (cls[0]=='I' && cls[1]=='O' && cls[2]=='M' && cls[3]=='e'\n")
    c = src.count(old2)
    assert c == 1, "rs_note anchor=%d" % c
    src = src.replace(old2, new2, 1)

    old3 = ('\t\tp = g0245d_pin_s(p, " sf");\n'
            '\t\tp = g0245d_report_u(p, g0245d_fst);\n')
    c = src.count(old3)
    assert c == 1, "sf drop anchor=%d" % c
    src = src.replace(old3, '', 1)

    old4 = ('\t\textern unsigned int g0245d_aap, g0245d_aas, g0245d_medn, g0245d_apcls;\n')
    new4 = ('\t\textern unsigned int g0245d_aap, g0245d_aas, g0245d_medn, g0245d_apcls;\n'
            '\t\textern unsigned int g0245d_arn, g0245d_arcls;\n')
    c = src.count(old4)
    assert c == 1, "extern anchor=%d" % c
    src = src.replace(old4, new4, 1)

    old5 = ('\t\tp = g0245d_pin_s(p, " ap");\n'
            '\t\tp = g0245d_report_u(p, g0245d_apcls);\n'
            '\t}\n')
    new5 = ('\t\tp = g0245d_pin_s(p, " ap");\n'
            '\t\tp = g0245d_report_u(p, g0245d_apcls);\n'
            '\t\tp = g0245d_pin_s(p, " ar");\n'
            '\t\tp = g0245d_report_u(p, g0245d_arn);\n'
            '\t\tp = g0245d_pin_s(p, " ac");\n'
            '\t\tp = g0245d_report_u(p, g0245d_arcls);\n'
            '\t}\n')
    c = src.count(old5)
    assert c == 1, "ap anchor=%d" % c
    src = src.replace(old5, new5, 1)

    open(ARM, "w", encoding="utf-8").write(src)
    print("patched", ARM)
print("PATCH1101 DONE")
