# -*- coding: utf-8 -*-
# v1068: the 32-entry serdes table only (v1067 showed the PCS group is
# harmless).  Readback proves whether the writes land (expect 0x0ac=0x14,
# 0x034=0x08, 0x070=0x0f, 0x0d0=0x82, 0x0dc=0x55, 0x01c=0x31, 0x024=0xde).
# sw[] layout: [0]=0xc0de1068, [1]=flags(1 aux,8 evcnt,0x100 mapfail)
#  [2]=0x0ac [3]=0x034 [4]=0x070 [5]=0x0d0 [6]=0x0dc [7]=0x01c [8]=0x024
#  [9]=pcs0x600 [10]=pcs0x77c [11]=rx0x440
#  [12..26]=DSTS x15  [27..41]=GEVNTCOUNT x15
#  [42]=DCFG [43]=DCTL [44]=DSTS [45]=GEV [46]=PIPECTL [47]=PHYCFG
ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
src = open(ARM, "r", encoding="utf-8").read()

if "v1068:" in src:
    print("PATCH1068 SKIP: already applied")
    raise SystemExit(0)

a = src.find("\t/* v1067: QMP PCS table writes only")
end_anchor = "\t\tg0245d_ud_sw[47] = d3[0xc200 / 4];\n\t}\n"
b = src.find(end_anchor)
assert a > 0 and b > a, "anchors a=%d b=%d" % (a, b)
end = b + len(end_anchor)

NEW = (
"\t/* v1068: QMP serdes table (32 writes) + readback. */\n"
"\t{\n"
"\t\tunsigned int *qm;\n"
"\t\tunsigned int qsi, acfg, qv, qds, qev;\n"
"\t\tstatic const unsigned int sd[64] = {\n"
"\t\t\t0x0ac, 0x14, 0x034, 0x08, 0x174, 0x30, 0x194, 0x06,\n"
"\t\t\t0x19c, 0x01, 0x178, 0x00, 0x070, 0x0f, 0x048, 0x0f,\n"
"\t\t\t0x03c, 0x04, 0x0d0, 0x82, 0x0dc, 0x55, 0x0e0, 0x55,\n"
"\t\t\t0x0e4, 0x03, 0x078, 0x0b, 0x084, 0x16, 0x090, 0x28,\n"
"\t\t\t0x108, 0x80, 0x124, 0x00, 0x04c, 0x15, 0x050, 0x34,\n"
"\t\t\t0x054, 0x00, 0x18c, 0x00, 0x0cc, 0x00, 0x128, 0x00,\n"
"\t\t\t0x00c, 0x0a, 0x010, 0x01, 0x01c, 0x31, 0x020, 0x01,\n"
"\t\t\t0x014, 0x00, 0x018, 0x00, 0x024, 0xde, 0x028, 0x07\n"
"\t\t};\n"
"\t\tfor (qsi = 0u; qsi < 64u; qsi++) {\n"
"\t\t\tg0245d_ud_sw[qsi] = 0u;\n"
"\t\t}\n"
"\t\tg0245d_ud_sw[0] = 0xc0de1068u;\n"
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
"\t\t\tfor (qsi = 0u; qsi < 64u; qsi += 2u) {\n"
"\t\t\t\tqm[sd[qsi] / 4] = sd[qsi + 1u];\n"
"\t\t\t}\n"
"\t\t\tg0245d_ud_sw[2] = qm[0x0ac / 4];\n"
"\t\t\tg0245d_ud_sw[3] = qm[0x034 / 4];\n"
"\t\t\tg0245d_ud_sw[4] = qm[0x070 / 4];\n"
"\t\t\tg0245d_ud_sw[5] = qm[0x0d0 / 4];\n"
"\t\t\tg0245d_ud_sw[6] = qm[0x0dc / 4];\n"
"\t\t\tg0245d_ud_sw[7] = qm[0x01c / 4];\n"
"\t\t\tg0245d_ud_sw[8] = qm[0x024 / 4];\n"
"\t\t\tg0245d_ud_sw[9] = qm[0x600 / 4];\n"
"\t\t\tg0245d_ud_sw[10] = qm[0x600 / 4 + 0x17c / 4];\n"
"\t\t\tg0245d_ud_sw[11] = qm[0x400 / 4 + 0x40 / 4];\n"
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
print("PATCH1068 OK: QMP serdes table (32 writes) + readback")
