# -*- coding: utf-8 -*-
# v1067: bisect the QMP write hang.  v1066 proved a single serdes write
# (0x0ac=0x14) lands (readback 0x14) and 900E still arrives.  v1065 wrote
# all 54 table entries and lost 900E.  Next group: the 9 PCS writes only.
# sw[] layout: [0]=0xc0de1067, [1]=flags(1 aux,8 evcnt,0x100 mapfail)
#  [2]=qmp[0x000] [3]=0x004 [4]=0x0ac [5]=0x600 [6]=0x600+0x17c [7]=0x0d0
#  [8]=0x0c0 [9]=0x070 [10]=0x440 [11]=0x268
#  [12..26]=DSTS x15  [27..41]=GEVNTCOUNT x15
#  [42]=DCFG [43]=DCTL [44]=DSTS [45]=GEV [46]=PIPECTL [47]=PHYCFG
ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
src = open(ARM, "r", encoding="utf-8").read()

if "v1067:" in src:
    print("PATCH1067 SKIP: already applied")
    raise SystemExit(0)

a = src.find("\t/* v1066: single QMP serdes write")
end_anchor = "\t\tg0245d_ud_sw[47] = d3[0xc200 / 4];\n\t}\n"
b = src.find(end_anchor)
assert a > 0 and b > a, "anchors a=%d b=%d" % (a, b)
end = b + len(end_anchor)

NEW = (
"\t/* v1067: QMP PCS table writes only (9 regs) + readback. */\n"
"\t{\n"
"\t\tunsigned int *qm;\n"
"\t\tunsigned int qsi, acfg, qv, qds, qev;\n"
"\t\tstatic const unsigned int pd[18] = {\n"
"\t\t\t0x0c4, 0x03, 0x0c0, 0x02, 0x0c8, 0x09, 0x0cc, 0x42,\n"
"\t\t\t0x0d0, 0x85, 0x080, 0xd1, 0x084, 0x1f, 0x088, 0x47,\n"
"\t\t\t0x064, 0x08\n"
"\t\t};\n"
"\t\tfor (qsi = 0u; qsi < 64u; qsi++) {\n"
"\t\t\tg0245d_ud_sw[qsi] = 0u;\n"
"\t\t}\n"
"\t\tg0245d_ud_sw[0] = 0xc0de1067u;\n"
"\t\tgc[0x8800c / 4] = gc[0x8800c / 4] | 1u;\n"
"\t\tacfg = gc[0x50010 / 4];\n"
"\t\tacfg = (acfg & ~(0x1fu | 0x700u | 0x3000u | (1u << 20))) | 0x1fu;\n"
"\t\tgc[0x50010 / 4] = acfg;\n"
"\t\tgc[0x5000c / 4] = gc[0x5000c / 4] | 1u;\n"
"\t\tfor (qsi = 0u; qsi < 200u; qsi++) {\n"
"\t\t\tif ((gc[0x5000c / 4] & 1u) == 0u) {\n"
"\t\t\t\tbreak;\n"
"\t\t\t}\n"
"\t\t}\n"
"\t\tgc[0x50020 / 4] = 1u;\n"
"\t\tgc[0x50024 / 4] = 1u;\n"
"\t\tg0245d_ud_ms(1);\n"
"\t\tgc[0x50024 / 4] = 0u;\n"
"\t\tgc[0x50020 / 4] = 0u;\n"
"\t\tg0245d_ud_ms(1);\n"
"\t\tgc[0x50000 / 4] = gc[0x50000 / 4] | 1u;\n"
"\t\tgc[0x50004 / 4] = gc[0x50004 / 4] | 1u;\n"
"\t\tg0245d_ud_sw[1] |= 1u;\n"
"\t\tqm = g0245d_usb_map(0x07410000UL, 0x2000UL);\n"
"\t\tif (qm != 0) {\n"
"\t\t\tfor (qsi = 0u; qsi < 18u; qsi += 2u) {\n"
"\t\t\t\tqm[0x600 / 4 + pd[qsi] / 4] = pd[qsi + 1u];\n"
"\t\t\t}\n"
"\t\t\tg0245d_ud_sw[2] = qm[0x000 / 4];\n"
"\t\t\tg0245d_ud_sw[3] = qm[0x004 / 4];\n"
"\t\t\tg0245d_ud_sw[4] = qm[0x0ac / 4];\n"
"\t\t\tg0245d_ud_sw[5] = qm[0x600 / 4];\n"
"\t\t\tg0245d_ud_sw[6] = qm[0x600 / 4 + 0x17c / 4];\n"
"\t\t\tg0245d_ud_sw[7] = qm[0x0d0 / 4];\n"
"\t\t\tg0245d_ud_sw[8] = qm[0x0c0 / 4];\n"
"\t\t\tg0245d_ud_sw[9] = qm[0x070 / 4];\n"
"\t\t\tg0245d_ud_sw[10] = qm[0x400 / 4 + 0x40 / 4];\n"
"\t\t\tg0245d_ud_sw[11] = qm[0x200 / 4 + 0x68 / 4];\n"
"\t\t} else {\n"
"\t\t\tg0245d_ud_sw[1] |= 0x100u;\n"
"\t\t}\n"
"\t\tqv = d3[0xc704 / 4];\n"
"\t\td3[0xc704 / 4] = qv & ~(1u << 31);\n"
"\t\t__asm__ volatile(\"dsb sy\");\n"
"\t\tg0245d_ud_ms(50);\n"
"\t\tqds = d3[0xc700 / 4];\n"
"\t\td3[0xc700 / 4] = (qds & ~7u) | 4u;\n"
"\t\t__asm__ volatile(\"dsb sy\");\n"
"\t\td3[0xc704 / 4] = qv | (1u << 31);\n"
"\t\t__asm__ volatile(\"dsb sy\");\n"
"\t\tqev = d3[0xc40c / 4];\n"
"\t\tfor (qsi = 0u; qsi < 15u; qsi++) {\n"
"\t\t\tg0245d_ud_ms(500);\n"
"\t\t\tg0245d_ud_sw[12u + qsi] = d3[0xc70c / 4];\n"
"\t\t\tg0245d_ud_sw[27u + qsi] = d3[0xc40c / 4];\n"
"\t\t\tif (d3[0xc40c / 4] != qev) {\n"
"\t\t\t\tg0245d_ud_sw[1] |= 8u;\n"
"\t\t\t}\n"
"\t\t}\n"
"\t\tg0245d_ud_sw[42] = d3[0xc700 / 4];\n"
"\t\tg0245d_ud_sw[43] = d3[0xc704 / 4];\n"
"\t\tg0245d_ud_sw[44] = d3[0xc70c / 4];\n"
"\t\tg0245d_ud_sw[45] = d3[0xc40c / 4];\n"
"\t\tg0245d_ud_sw[46] = d3[0xc2c0 / 4];\n"
"\t\tg0245d_ud_sw[47] = d3[0xc200 / 4];\n"
"\t}\n")

src = src[:a] + NEW + src[end:]
open(ARM, "w", encoding="utf-8").write(src)
print("PATCH1067 OK: QMP PCS table (9 writes) only + readback")
