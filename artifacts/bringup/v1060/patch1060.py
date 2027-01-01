# -*- coding: utf-8 -*-
# v1060: bring up the USB3 SuperSpeed PHY (14nm QMP @ 0x7410000), then
# connect at SS.  Source of truth: Linux v5.4 phy-qcom-qmp (msm8996_usb3phy_cfg)
# + gcc-msm8996 (aux RCG/CBCR 0x50000/0x5000c/0x50010, resets 0x50020/0x50024,
# pipe 0x50004, clkref 0x8800c (19.2MHz xo), AHB2PHY 0x6a004 already on).
# DT: phy@7410000 reg 0x1c4 (serdes), lane@7410200 tx, 0x7410400 rx,
#     0x7410600 pcs.
# Sequence (v5.4 qcom_qmp_phy_com_init + qcom_qmp_phy_enable):
#   clkref on; aux RCG = XO/32 = 1.2MHz (CFG 0x1f + update); assert both
#   resets then release in reverse; aux branch on; pcs[0x04]|=1 (power up);
#   serdes_tbl(32), tx_tbl(3), rx_tbl(10), pcs_tbl(9); pipe branch on;
#   pcs[0x00]&=~1 (SW_RESET release); pcs[0x08]|=3 (SERDES_START|PCS_START);
#   poll pcs[0x17c]&0x40==0 (PHYSTATUS); then DCFG.DEVSPEED=4 + reconnect,
#   sample DSTS/GEVNTCOUNT 15x.
# sw[] layout (64 words, dumped at nd[219..282]):
#  [0]=0xc0de1060, [1]=flags(1 aux on,2 rcg upd ok,4 pcs ready,8 evcnt chg)
#  [2]=aux CBCR [3]=pipe CBCR [4]=clkref [5]=pcs_status [6]=poll n
#  [7]=serdes@0xac [8]=serdes@0xd0 [9]=pcs@0x64 [10]=BCR50020 [11]=BCR50024
#  [12..15]=pre-init serdes[0],serdes[1],pcs[0],pcs@0x17c
#  [16]=aux cmd [17]=aux cfg [18]=pcs@0x00 [19]=pcs@0x08
#  [20..34]=DSTS x15  [35..49]=GEVNTCOUNT x15
#  [50..53]=final DCFG,DCTL,DSTS,GEVNTCOUNT
ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
src = open(ARM, "r", encoding="utf-8").read()

if "v1060:" in src:
    print("PATCH1060 SKIP: already applied")
    raise SystemExit(0)

# ---- 1: enlarge sw[] 40 -> 64 ---------------------------------------------
OLD1 = "unsigned int g0245d_ud_sw[40];\n"
assert src.count(OLD1) == 1, "OLD1 count %d" % src.count(OLD1)
src = src.replace(OLD1, "unsigned int g0245d_ud_sw[64];\n")

# ---- 2: replace the whole v1059 block -------------------------------------
a = src.find("\t/* v1059: follow-up on v1058's only responder")
end_anchor = ("\t\td3[0xc704 / 4] = d3[0xc704 / 4] | (1u << 31);\n"
              "\t\t__asm__ volatile(\"dsb sy\");\n\t}\n")
b = src.find(end_anchor)
assert a > 0 and b > a, "anchors: a=%d b=%d" % (a, b)
end = b + len(end_anchor)

NEW = (
"\t/* v1060: bring up the USB3 SS PHY (QMP 14nm @ 0x7410000) following\n"
"\t   Linux phy-qcom-qmp msm8996_usb3phy_cfg, then connect at SS. */\n"
"\t{\n"
"\t\tunsigned int *qm;\n"
"\t\tunsigned int qsi, qaux, qpipe, qst, qtry, qv, qds, qev;\n"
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
"\t\tstatic const unsigned int td[6] = {\n"
"\t\t\t0x068, 0x45, 0x0ac, 0x12, 0x094, 0x06\n"
"\t\t};\n"
"\t\tstatic const unsigned int rd[20] = {\n"
"\t\t\t0x040, 0x0b, 0x01c, 0x04, 0x0d8, 0x02, 0x0dc, 0x4c,\n"
"\t\t\t0x0e0, 0xbb, 0x108, 0x77, 0x10c, 0x80, 0x114, 0x03,\n"
"\t\t\t0x118, 0x18, 0x11c, 0x16\n"
"\t\t};\n"
"\t\tstatic const unsigned int pd[18] = {\n"
"\t\t\t0x0c4, 0x03, 0x0c0, 0x02, 0x0c8, 0x09, 0x0cc, 0x42,\n"
"\t\t\t0x0d0, 0x85, 0x080, 0xd1, 0x084, 0x1f, 0x088, 0x47,\n"
"\t\t\t0x064, 0x08\n"
"\t\t};\n"
"\n"
"\t\tfor (qsi = 0u; qsi < 64u; qsi++) {\n"
"\t\t\tg0245d_ud_sw[qsi] = 0u;\n"
"\t\t}\n"
"\t\tg0245d_ud_sw[0] = 0xc0de1060u;\n"
"\n"
"\t\tqm = g0245d_usb_map(0x07410000UL, 0x2000UL);\n"
"\t\tif (qm != 0) {\n"
"\t\t\tg0245d_ud_sw[12] = qm[0x000 / 4];\n"
"\t\t\tg0245d_ud_sw[13] = qm[0x004 / 4];\n"
"\t\t\tg0245d_ud_sw[14] = qm[0x600 / 4];\n"
"\t\t\tg0245d_ud_sw[15] = qm[0x600 / 4 + 0x17c / 4];\n"
"\t\t\t/* ref 19.2MHz + aux RCG -> XO/32 = 1.2MHz (CFG 0x1f) */\n"
"\t\t\tgc[0x8800c / 4] = gc[0x8800c / 4] | 1u;\n"
"\t\t\t{\n"
"\t\t\t\tunsigned int acfg = gc[0x50010 / 4];\n"
"\t\t\t\tacfg = (acfg & ~(0x1fu | 0x700u | 0x3000u | (1u << 20))) | 0x1fu;\n"
"\t\t\t\tgc[0x50010 / 4] = acfg;\n"
"\t\t\t}\n"
"\t\t\tgc[0x5000c / 4] = gc[0x5000c / 4] | 1u;\n"
"\t\t\tqtry = 0u;\n"
"\t\t\tfor (qsi = 0u; qsi < 200u; qsi++) {\n"
"\t\t\t\tif ((gc[0x5000c / 4] & 1u) == 0u) {\n"
"\t\t\t\t\tbreak;\n"
"\t\t\t\t}\n"
"\t\t\t\tqtry++;\n"
"\t\t\t}\n"
"\t\t\tg0245d_ud_sw[16] = gc[0x5000c / 4];\n"
"\t\t\tg0245d_ud_sw[17] = gc[0x50010 / 4];\n"
"\t\t\tif ((gc[0x5000c / 4] & 1u) == 0u) {\n"
"\t\t\t\tg0245d_ud_sw[1] |= 2u;\n"
"\t\t\t}\n"
"\t\t\t/* resets: assert both, release in reverse order */\n"
"\t\t\tgc[0x50020 / 4] = 1u;\n"
"\t\t\tgc[0x50024 / 4] = 1u;\n"
"\t\t\tg0245d_ud_ms(1);\n"
"\t\t\tgc[0x50024 / 4] = 0u;\n"
"\t\t\tgc[0x50020 / 4] = 0u;\n"
"\t\t\tg0245d_ud_ms(1);\n"
"\t\t\tgc[0x50000 / 4] = gc[0x50000 / 4] | 1u;\n"
"\t\t\tqaux = gc[0x50000 / 4];\n"
"\t\t\tg0245d_ud_sw[2] = qaux;\n"
"\t\t\tif ((qaux & 1u) != 0u) {\n"
"\t\t\t\tg0245d_ud_sw[1] |= 1u;\n"
"\t\t\t}\n"
"\t\t\tg0245d_ud_sw[4] = gc[0x8800c / 4];\n"
"\t\t\tqm[0x600 / 4 + 0x04 / 4] = qm[0x600 / 4 + 0x04 / 4] | 1u;\n"
"\t\t\tfor (qsi = 0u; qsi < 64u; qsi += 2u) {\n"
"\t\t\t\tqm[sd[qsi] / 4] = sd[qsi + 1u];\n"
"\t\t\t}\n"
"\t\t\tfor (qsi = 0u; qsi < 6u; qsi += 2u) {\n"
"\t\t\t\tqm[0x200 / 4 + td[qsi] / 4] = td[qsi + 1u];\n"
"\t\t\t}\n"
"\t\t\tfor (qsi = 0u; qsi < 20u; qsi += 2u) {\n"
"\t\t\t\tqm[0x400 / 4 + rd[qsi] / 4] = rd[qsi + 1u];\n"
"\t\t\t}\n"
"\t\t\tfor (qsi = 0u; qsi < 18u; qsi += 2u) {\n"
"\t\t\t\tqm[0x600 / 4 + pd[qsi] / 4] = pd[qsi + 1u];\n"
"\t\t\t}\n"
"\t\t\tgc[0x50004 / 4] = gc[0x50004 / 4] | 1u;\n"
"\t\t\tqpipe = gc[0x50004 / 4];\n"
"\t\t\tg0245d_ud_sw[3] = qpipe;\n"
"\t\t\tqm[0x600 / 4] = qm[0x600 / 4] & ~1u;\n"
"\t\t\tqm[0x600 / 4 + 0x08 / 4] = qm[0x600 / 4 + 0x08 / 4] | 3u;\n"
"\t\t\tqtry = 0u;\n"
"\t\t\tfor (qsi = 0u; qsi < 400u; qsi++) {\n"
"\t\t\t\tif ((qm[0x600 / 4 + 0x17c / 4] & 0x40u) == 0u) {\n"
"\t\t\t\t\tbreak;\n"
"\t\t\t\t}\n"
"\t\t\t\tg0245d_ud_ms(1);\n"
"\t\t\t\tqtry++;\n"
"\t\t\t}\n"
"\t\t\tqst = qm[0x600 / 4 + 0x17c / 4];\n"
"\t\t\tg0245d_ud_sw[5] = qst;\n"
"\t\t\tg0245d_ud_sw[6] = qtry;\n"
"\t\t\tif ((qst & 0x40u) == 0u) {\n"
"\t\t\t\tg0245d_ud_sw[1] |= 4u;\n"
"\t\t\t}\n"
"\t\t\tg0245d_ud_sw[7] = qm[0x0ac / 4];\n"
"\t\t\tg0245d_ud_sw[8] = qm[0x0d0 / 4];\n"
"\t\t\tg0245d_ud_sw[9] = qm[0x600 / 4 + 0x64 / 4];\n"
"\t\t\tg0245d_ud_sw[10] = gc[0x50020 / 4];\n"
"\t\t\tg0245d_ud_sw[11] = gc[0x50024 / 4];\n"
"\t\t\tg0245d_ud_sw[18] = qm[0x600 / 4];\n"
"\t\t\tg0245d_ud_sw[19] = qm[0x600 / 4 + 0x08 / 4];\n"
"\t\t}\n"
"\t\t/* connect at SS and sample */\n"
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
"\t\t\tg0245d_ud_sw[20u + qsi] = d3[0xc70c / 4];\n"
"\t\t\tg0245d_ud_sw[35u + qsi] = d3[0xc40c / 4];\n"
"\t\t\tif (d3[0xc40c / 4] != qev) {\n"
"\t\t\t\tg0245d_ud_sw[1] |= 8u;\n"
"\t\t\t}\n"
"\t\t}\n"
"\t\tg0245d_ud_sw[50] = d3[0xc700 / 4];\n"
"\t\tg0245d_ud_sw[51] = d3[0xc704 / 4];\n"
"\t\tg0245d_ud_sw[52] = d3[0xc70c / 4];\n"
"\t\tg0245d_ud_sw[53] = d3[0xc40c / 4];\n"
"\t}\n")

src = src[:a] + NEW + src[end:]

# ---- 3: widen the RATS sw[] copy 36 -> 64 ---------------------------------
OLD3 = "\t\t\tfor (nk = 0u; nk < 36u; nk++) {\n"
assert src.count(OLD3) == 2, "OLD3 count %d" % src.count(OLD3)
src = src.replace(OLD3, "\t\t\tfor (nk = 0u; nk < 64u; nk++) {\n")

open(ARM, "w", encoding="utf-8").write(src)
print("PATCH1060 OK: QMP USB3 SS PHY init (msm8996 tables) + SS connect sample, 64-word sw[]")
