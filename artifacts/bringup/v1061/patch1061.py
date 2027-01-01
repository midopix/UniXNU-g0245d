# -*- coding: utf-8 -*-
# v1061: GCC-only SS PHY bring-up (NO QMP MMIO).  v1060 got zero USB
# events after flashing => hard hang, prime suspect = touching 0x7410000
# while the PHY domain is unpowered (AHB bus lockup).  v1061 only touches
# GCC regs (safe, mapped and clocked): clkref 0x8800c, aux RCG 0x5000c/0x50010,
# resets 0x50020/0x50024, aux CBCR 0x50000, pipe CBCR 0x50004.  Then DCFG
# speed=4 + reconnect and 15x DSTS/GEVNTCOUNT sampling.
# sw[] layout (64 words, nd[219..282]):
#  [0]=0xc0de1061, [1]=flags(2 rcg upd ok,1 aux on,4 pipe on? just echo,8 evcnt chg)
#  [2]=aux CBCR [3]=pipe CBCR [4]=clkref [5]=aux cmd [6]=aux cfg
#  [7]=BCR50020 [8]=BCR50024
#  [9]=pre 0x50000 [10]=pre 0x50004 [11]=pre 0x8800c
#  [12..26]=DSTS x15  [27..41]=GEVNTCOUNT x15
#  [42]=DCFG [43]=DCTL [44]=DSTS [45]=GEVNTCOUNT [46]=GUSB3PIPECTL0 [47]=GUSB2PHYCFG0
ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
src = open(ARM, "r", encoding="utf-8").read()

if "v1061:" in src:
    print("PATCH1061 SKIP: already applied")
    raise SystemExit(0)

a = src.find("\t/* v1060: bring up the USB3 SS PHY")
end_anchor = "\t\tg0245d_ud_sw[53] = d3[0xc40c / 4];\n\t}\n"
b = src.find(end_anchor)
assert a > 0 and b > a, "anchors a=%d b=%d" % (a, b)
end = b + len(end_anchor)

NEW = (
"\t/* v1061: GCC-only SS PHY clock/reset bring-up (no QMP MMIO), then\n"
"\t   connect at SS and sample DSTS/GEVNTCOUNT. */\n"
"\t{\n"
"\t\tunsigned int qsi, qv, qds, qev, acfg;\n"
"\t\tfor (qsi = 0u; qsi < 64u; qsi++) {\n"
"\t\t\tg0245d_ud_sw[qsi] = 0u;\n"
"\t\t}\n"
"\t\tg0245d_ud_sw[0] = 0xc0de1061u;\n"
"\t\tg0245d_ud_sw[9] = gc[0x50000 / 4];\n"
"\t\tg0245d_ud_sw[10] = gc[0x50004 / 4];\n"
"\t\tg0245d_ud_sw[11] = gc[0x8800c / 4];\n"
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
"\t\tg0245d_ud_sw[5] = gc[0x5000c / 4];\n"
"\t\tg0245d_ud_sw[6] = gc[0x50010 / 4];\n"
"\t\tif ((gc[0x5000c / 4] & 1u) == 0u) {\n"
"\t\t\tg0245d_ud_sw[1] |= 2u;\n"
"\t\t}\n"
"\t\tgc[0x50020 / 4] = 1u;\n"
"\t\tgc[0x50024 / 4] = 1u;\n"
"\t\tg0245d_ud_ms(1);\n"
"\t\tgc[0x50024 / 4] = 0u;\n"
"\t\tgc[0x50020 / 4] = 0u;\n"
"\t\tg0245d_ud_ms(1);\n"
"\t\tgc[0x50000 / 4] = gc[0x50000 / 4] | 1u;\n"
"\t\tg0245d_ud_sw[2] = gc[0x50000 / 4];\n"
"\t\tif ((g0245d_ud_sw[2] & 1u) != 0u) {\n"
"\t\t\tg0245d_ud_sw[1] |= 1u;\n"
"\t\t}\n"
"\t\tgc[0x50004 / 4] = gc[0x50004 / 4] | 1u;\n"
"\t\tg0245d_ud_sw[3] = gc[0x50004 / 4];\n"
"\t\tg0245d_ud_sw[4] = gc[0x8800c / 4];\n"
"\t\tg0245d_ud_sw[7] = gc[0x50020 / 4];\n"
"\t\tg0245d_ud_sw[8] = gc[0x50024 / 4];\n"
"\t\t/* connect at SS */\n"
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
print("PATCH1061 OK: GCC-only SS PHY clk/reset + SS connect (no QMP MMIO), 64-word sw[]")
