# -*- coding: utf-8 -*-
# v1064: QMP MMIO READ-ONLY probe.  v1063 (v1062 GCC part + QMP writes/tables)
# produced no 900E; v1062 (GCC part only) did.  Bisect: keep the v1062 GCC
# clock/reset sequence and only READ a handful of QMP regs into sw[], no
# writes, no PCS start; then SS connect + 15x DSTS/GEVNTCOUNT.
# sw[] layout (64 words): [0]=0xc0de1064, [1]=flags(1 aux,8 evcnt,0x100 mapfail)
#  [2]=qmp0x000 [3]=0x004 [4]=0x0ac [5]=0x600 [6]=0x600+0x17c [7]=0x0d0
#  [8]=0x0c0 [9]=0x070 [10]=0x400+0x40 [11]=0x200+0x68
#  [12..26]=DSTS x15  [27..41]=GEVNTCOUNT x15
#  [42]=DCFG [43]=DCTL [44]=DSTS [45]=GEV [46]=PIPECTL [47]=PHYCFG
ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
src = open(ARM, "r", encoding="utf-8").read()

if "v1064:" in src:
    print("PATCH1064 SKIP: already applied")
    raise SystemExit(0)

a = src.find("\t/* v1063: QMP SS PHY init (v1060 payload + OOB fix)")
end_anchor = "\t\tg0245d_ud_sw[53] = d3[0xc40c / 4];\n\t}\n"
b = src.find(end_anchor)
assert a > 0 and b > a, "anchors a=%d b=%d" % (a, b)
end = b + len(end_anchor)

NEW = (
"\t/* v1064: QMP MMIO read-only probe (bisect v1063's silence): GCC\n"
"\t   clk/reset part only + read 10 QMP regs, no QMP writes. */\n"
"\t{\n"
"\t\tunsigned int *qm;\n"
"\t\tunsigned int qsi, acfg, qv, qds, qev;\n"
"\t\tfor (qsi = 0u; qsi < 64u; qsi++) {\n"
"\t\t\tg0245d_ud_sw[qsi] = 0u;\n"
"\t\t}\n"
"\t\tg0245d_ud_sw[0] = 0xc0de1064u;\n"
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
print("PATCH1064 OK: QMP read-only probe, GCC part only + 10 reg reads")
