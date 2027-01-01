# -*- coding: utf-8 -*-
# v1100: v1099 readout: a p95 r70 n11716 g0 f0 m8 x0 sg3 sf0 aa1 as3 md13
#   sg3 IOGUID start ok, aa1/as3 AppleAPFS* probe-hit + startCandidate ok,
#   md13 -> 13 IOMedia* registrations (slices published), but x0 -> the
#   APFS container superblock (NXSB) was NEVER read from disk, and p/r/n
#   stopped growing: everything settled without the container publishing.
# v1100 report:  a p<> r<> n<> m<> x<> sg<> sf<> aa<> as<> md<> ap<> br<> la<>
#   ap = which AppleAPFS class startCandidate ran (1 ContainerScheme,
#        2 Container, 3 Media, 4 Volume, 5 Snapshot, 9 other)
#   br = total block reads that reached NativeUfs8996 (g0245d_blk_reads)
#   la = last read LBA (g0245d_blk_lba)
import re
ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
IO = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/iokit/Kernel/IOService.cpp"

src = open(ARM, "r", encoding="utf-8").read()
if "g0245d_apcls" in src:
    print("SKIP", ARM)
else:
    m = re.search(r"^(unsigned int g0245d_aas;[^\n]*)\n", src, re.M)
    assert m, "aas decl anchor missing"
    new = (m.group(1) + "\n"
           "unsigned int g0245d_apcls;            /* v1100: which AppleAPFS class startCandidate ran */\n")
    src = src[:m.start()] + new + src[m.end():]

    old = ('\tp = g0245d_pin_s(p, " n");\n'
           '\tp = g0245d_report_u(p, g0245d_ring2_n & 0xfffffu);\n'
           '\tp = g0245d_pin_s(p, " g");\n'
           '\tp = g0245d_report_u(p, gcode);\n'
           '\tp = g0245d_pin_s(p, " f");\n'
           '\tp = g0245d_report_u(p, fcode);\n')
    new = ('\tp = g0245d_pin_s(p, " n");\n'
           '\tp = g0245d_report_u(p, g0245d_ring2_n & 0xfffffu);\n')
    c = src.count(old)
    assert c == 1, "g/f drop anchor=%d" % c
    src = src.replace(old, new, 1)

    old2 = ('\t\tp = g0245d_pin_s(p, " md");\n'
            '\t\tp = g0245d_report_u(p, g0245d_medn);\n'
            '\t}\n')
    new2 = ('\t\tp = g0245d_pin_s(p, " md");\n'
            '\t\tp = g0245d_report_u(p, g0245d_medn);\n'
            '\t\tp = g0245d_pin_s(p, " ap");\n'
            '\t\tp = g0245d_report_u(p, g0245d_apcls);\n'
            '\t}\n'
            '\t{\n'
            '\t\textern volatile unsigned int g0245d_blk_reads;\n'
            '\t\textern volatile unsigned int g0245d_blk_lba;\n'
            '\t\tp = g0245d_pin_s(p, " br");\n'
            '\t\tp = g0245d_report_u(p, g0245d_blk_reads & 0xffffu);\n'
            '\t\tp = g0245d_pin_s(p, " la");\n'
            '\t\tp = g0245d_report_u(p, g0245d_blk_lba & 0xffffu);\n'
            '\t}\n')
    c = src.count(old2)
    assert c == 1, "report tail anchor=%d" % c
    src = src.replace(old2, new2)
    open(ARM, "w", encoding="utf-8").write(src)
    print("patched", ARM)

io = open(IO, "r", encoding="utf-8").read()
if "g0245d_apcls" in io:
    print("SKIP", IO)
else:
    old = ("\t\t\t\t\t\t\textern unsigned int g0245d_gst, g0245d_fst;\n"
           "\t\t\t\t\t\t\textern unsigned int g0245d_aas;\n")
    new = ("\t\t\t\t\t\t\textern unsigned int g0245d_gst, g0245d_fst;\n"
           "\t\t\t\t\t\t\textern unsigned int g0245d_aas;\n"
           "\t\t\t\t\t\t\textern unsigned int g0245d_apcls;\n")
    c = io.count(old)
    assert c == 1, "start extern anchor=%d" % c
    io = io.replace(old, new, 1)

    old2 = ("\t\t\t\t\t\t\tif (gcn && gcn[0]=='A' && gcn[1]=='p' && gcn[2]=='p' && gcn[3]=='l'\n"
            "\t\t\t\t\t\t\t    && gcn[4]=='e' && gcn[5]=='A') {\n"
            "\t\t\t\t\t\t\t\tg0245d_aas = started ? 3u : 4u;\n"
            "\t\t\t\t\t\t\t}\n")
    new2 = ("\t\t\t\t\t\t\tif (gcn && gcn[0]=='A' && gcn[1]=='p' && gcn[2]=='p' && gcn[3]=='l'\n"
            "\t\t\t\t\t\t\t    && gcn[4]=='e' && gcn[5]=='A') {\n"
            "\t\t\t\t\t\t\t\tg0245d_aas = started ? 3u : 4u;\n"
            "\t\t\t\t\t\t\t\t/* v1100: 1 ContainerScheme 2 Container 3 Media 4 Volume 5 Snapshot 9 other */\n"
            "\t\t\t\t\t\t\t\tif (gcn[9]=='C') { g0245d_apcls = (gcn[18]=='S') ? 1u : 2u; }\n"
            "\t\t\t\t\t\t\t\telse if (gcn[9]=='M') { g0245d_apcls = 3u; }\n"
            "\t\t\t\t\t\t\t\telse if (gcn[9]=='V') { g0245d_apcls = 4u; }\n"
            "\t\t\t\t\t\t\t\telse if (gcn[9]=='S') { g0245d_apcls = 5u; }\n"
            "\t\t\t\t\t\t\t\telse { g0245d_apcls = 9u; }\n"
            "\t\t\t\t\t\t\t}\n")
    c = io.count(old2)
    assert c == 1, "apcls anchor=%d" % c
    io = io.replace(old2, new2, 1)
    open(IO, "w", encoding="utf-8").write(io)
    print("patched", IO)
print("PATCH1100 DONE")
