# -*- coding: utf-8 -*-
# v1102: v1101 end-state reading:
#   a p95 r70 n11627 m8 x0 sg3 aa1 as3 md13 ap4 ar10 ac14 br1265 la1
#   ar10/ac14 -> 10 AppleAPFS* services registered, the last one
#   AppleAPFSVolumeBSDClient (14 = 4 + 10) -> APFS volumes exist with BSD
#   clients. So where does boot stop? bsd_init's g0245d_ckpt has numbered
#   checkpoints (91 setconf, 92 vfs_mountroot enter, 93 mounted).
# v1102 report: a p<> r<> n<> m<> x<> sg-dropped aa<> as<> md<> ap-dropped
#                ar<> ac<> br<> la-dropped ck<> me<> mo<>
#   ck = g0245d_ckpt boot checkpoint (masked 0xff)
#   me = last vfs_mountroot() errno (0 if it returned 0)
#   mo = 1 once mountroot returned 0
import re
ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
BSD = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/bsd/kern/bsd_init.c"

src = open(ARM, "r", encoding="utf-8").read()
if "g0245d_mrok" in src:
    print("SKIP", ARM)
else:
    m = re.search(r"^(unsigned int g0245d_arcls;[^\n]*)\n", src, re.M)
    assert m, "arcls decl anchor missing"
    new = (m.group(1) + "\n"
           "unsigned int g0245d_mrn;              /* v1102: vfs_mountroot attempts */\n"
           "unsigned int g0245d_mrerr;            /* v1102: last vfs_mountroot errno */\n"
           "unsigned int g0245d_mrok;             /* v1102: 1 once mountroot returned 0 */\n")
    src = src[:m.start()] + new + src[m.end():]

    old = ('\t\tp = g0245d_pin_s(p, " sg");\n'
           '\t\tp = g0245d_report_u(p, g0245d_gst);\n')
    c = src.count(old)
    assert c == 1, "sg drop=%d" % c
    src = src.replace(old, '', 1)

    old = ('\t\tp = g0245d_pin_s(p, " ap");\n'
           '\t\tp = g0245d_report_u(p, g0245d_apcls);\n')
    c = src.count(old)
    assert c == 1, "ap drop=%d" % c
    src = src.replace(old, '', 1)

    old = ('\t\tp = g0245d_pin_s(p, " la");\n'
           '\t\tp = g0245d_report_u(p, g0245d_blk_lba & 0xffffu);\n')
    c = src.count(old)
    assert c == 1, "la drop=%d" % c
    src = src.replace(old, '', 1)

    old2 = ('\t\textern volatile unsigned int g0245d_blk_reads;\n'
            '\t\textern volatile unsigned int g0245d_blk_lba;\n')
    new2 = ('\t\textern volatile unsigned int g0245d_blk_reads;\n'
            '\t\textern volatile unsigned int g0245d_blk_lba;\n'
            '\t\textern unsigned int g0245d_ckpt;\n'
            '\t\textern unsigned int g0245d_mrn, g0245d_mrerr, g0245d_mrok;\n')
    c = src.count(old2)
    assert c == 1, "extern2 anchor=%d" % c
    src = src.replace(old2, new2, 1)

    old3 = ('\t\tp = g0245d_pin_s(p, " br");\n'
            '\t\tp = g0245d_report_u(p, g0245d_blk_reads & 0xffffu);\n'
            '\t}\n')
    new3 = ('\t\tp = g0245d_pin_s(p, " br");\n'
            '\t\tp = g0245d_report_u(p, g0245d_blk_reads & 0xffffu);\n'
            '\t\tp = g0245d_pin_s(p, " ck");\n'
            '\t\tp = g0245d_report_u(p, g0245d_ckpt & 0xffu);\n'
            '\t\tp = g0245d_pin_s(p, " me");\n'
            '\t\tp = g0245d_report_u(p, g0245d_mrerr);\n'
            '\t\tp = g0245d_pin_s(p, " mo");\n'
            '\t\tp = g0245d_report_u(p, g0245d_mrok);\n'
            '\t}\n')
    c = src.count(old3)
    assert c == 1, "br block anchor=%d" % c
    src = src.replace(old3, new3, 1)
    open(ARM, "w", encoding="utf-8").write(src)
    print("patched", ARM)

bsd = open(BSD, "r", encoding="utf-8").read()
if "g0245d_mrn" in bsd:
    print("SKIP", BSD)
else:
    old = ('\t\t{ extern void g0245d_trace_u(const char *, unsigned int);\n'
           '\t\t  g0245d_trace_u("v293 mr ret err", (unsigned int)err); }\n')
    new = (old +
           '\t\t{ extern unsigned int g0245d_mrn, g0245d_mrerr;\n'
           '\t\t  g0245d_mrn++; g0245d_mrerr = (unsigned int)err; }\n')
    c = bsd.count(old)
    assert c == 1, "mr err anchor=%d" % c
    bsd = bsd.replace(old, new, 1)

    old2 = ('\t\t\t{ extern void g0245d_trace(const char *);\n'
            '\t\t\t  g0245d_trace("v293 mr ret ok"); }\n')
    new2 = (old2 +
            '\t\t\t{ extern unsigned int g0245d_mrn, g0245d_mrerr, g0245d_mrok;\n'
            '\t\t\t  g0245d_mrn++; g0245d_mrerr = 0u; g0245d_mrok = 1u; }\n')
    c = bsd.count(old2)
    assert c == 1, "mr ok anchor=%d" % c
    bsd = bsd.replace(old2, new2, 1)
    open(BSD, "w", encoding="utf-8").write(bsd)
    print("patched", BSD)
print("PATCH1102 DONE")
