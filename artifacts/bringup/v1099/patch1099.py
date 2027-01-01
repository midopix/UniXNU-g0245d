# -*- coding: utf-8 -*-
# v1099 report extension: aa<AppleAPFS probe> as<AppleAPFS start> md<IOMedia* registrations>
import re
ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
IO = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/iokit/Kernel/IOService.cpp"

src = open(ARM, "r", encoding="utf-8").read()
if "g0245d_aap" in src:
    print("SKIP", ARM)
else:
    m = re.search(r"^(unsigned int g0245d_rs_mdn;[^\n]*)\n", src, re.M)
    assert m, "rs_mdn anchor missing"
    new = (m.group(1) + "\n"
           "unsigned int g0245d_medn;              /* v1099: IOMedia* registerService calls */\n"
           "unsigned int g0245d_aap;               /* v1099: last AppleAPFS* probe: 0 nil, 1 hit */\n"
           "unsigned int g0245d_aas;               /* v1099: last AppleAPFS* startCandidate: 0 none, 3 ok, 4 fail */\n")
    src = src[:m.start()] + new + src[m.end():]

    old2 = "\tif (cls == 0) { return; }\n\tslot = g0245d_rs_n & 7u;\n"
    new2 = ("\tif (cls == 0) { return; }\n"
            "\tif (cls[0]=='I' && cls[1]=='O' && cls[2]=='M' && cls[3]=='e'\n"
            "\t    && cls[4]=='d' && cls[5]=='i' && cls[6]=='a') { g0245d_medn++; }\n"
            "\tslot = g0245d_rs_n & 7u;\n")
    c = src.count(old2)
    assert c == 1, "rs_note anchor=%d" % c
    src = src.replace(old2, new2, 1)

    old3 = ('\t\textern unsigned int g0245d_gst, g0245d_fst;\n'
            '\t\tp = g0245d_pin_s(p, " sg");\n'
            '\t\tp = g0245d_report_u(p, g0245d_gst);\n'
            '\t\tp = g0245d_pin_s(p, " sf");\n'
            '\t\tp = g0245d_report_u(p, g0245d_fst);\n'
            '\t}\n')
    new3 = ('\t\textern unsigned int g0245d_gst, g0245d_fst;\n'
            '\t\textern unsigned int g0245d_aap, g0245d_aas, g0245d_medn;\n'
            '\t\tp = g0245d_pin_s(p, " sg");\n'
            '\t\tp = g0245d_report_u(p, g0245d_gst);\n'
            '\t\tp = g0245d_pin_s(p, " sf");\n'
            '\t\tp = g0245d_report_u(p, g0245d_fst);\n'
            '\t\tp = g0245d_pin_s(p, " aa");\n'
            '\t\tp = g0245d_report_u(p, g0245d_aap);\n'
            '\t\tp = g0245d_pin_s(p, " as");\n'
            '\t\tp = g0245d_report_u(p, g0245d_aas);\n'
            '\t\tp = g0245d_pin_s(p, " md");\n'
            '\t\tp = g0245d_report_u(p, g0245d_medn);\n'
            '\t}\n')
    c = src.count(old3)
    assert c == 1, "report anchor=%d" % c
    src = src.replace(old3, new3, 1)
    open(ARM, "w", encoding="utf-8").write(src)
    print("patched", ARM)

io = open(IO, "r", encoding="utf-8").read()
if "g0245d_aap" in io:
    print("SKIP", IO)
else:
    old = "\t\t\t\tg0245d_pname_res( newInst ? 1u : 0u );\n"
    new = ("\t\t\t\tg0245d_pname_res( newInst ? 1u : 0u );\n"
           "\t\t\t\t/* g0245d v1099: last AppleAPFS* probe result */\n"
           "\t\t\t\t{\n"
           "\t\t\t\t\tconst char *acn = inst->getMetaClass()->getClassName();\n"
           "\t\t\t\t\textern unsigned int g0245d_aap;\n"
           "\t\t\t\t\tif (acn && acn[0]=='A' && acn[1]=='p' && acn[2]=='p' && acn[3]=='l'\n"
           "\t\t\t\t\t    && acn[4]=='e' && acn[5]=='A') {\n"
           "\t\t\t\t\t\tg0245d_aap = newInst ? 1u : 0u;\n"
           "\t\t\t\t\t}\n"
           "\t\t\t\t}\n")
    c = io.count(old)
    assert c == 1, "probe anchor=%d" % c
    io = io.replace(old, new, 1)

    old2 = "\t\t\t\t\t\t\textern unsigned int g0245d_gst, g0245d_fst;\n"
    new2 = ("\t\t\t\t\t\t\textern unsigned int g0245d_gst, g0245d_fst;\n"
            "\t\t\t\t\t\t\textern unsigned int g0245d_aas;\n")
    c = io.count(old2)
    assert c == 1, "start extern anchor=%d" % c
    io = io.replace(old2, new2, 1)

    old3 = ("\t\t\t\t\t\t\tif (gcn && gcn[0]=='I' && gcn[1]=='O' && gcn[2]=='F' && gcn[3]=='D') {\n"
            "\t\t\t\t\t\t\t\tg0245d_fst = started ? 3u : 4u;\n"
            "\t\t\t\t\t\t\t}\n")
    new3 = old3 + ("\t\t\t\t\t\t\tif (gcn && gcn[0]=='A' && gcn[1]=='p' && gcn[2]=='p' && gcn[3]=='l'\n"
                   "\t\t\t\t\t\t\t    && gcn[4]=='e' && gcn[5]=='A') {\n"
                   "\t\t\t\t\t\t\t\tg0245d_aas = started ? 3u : 4u;\n"
                   "\t\t\t\t\t\t\t}\n")
    c = io.count(old3)
    assert c == 1, "start anchor=%d" % c
    io = io.replace(old3, new3, 1)
    open(IO, "w", encoding="utf-8").write(io)
    print("patched", IO)
print("PATCH1099 DONE")
