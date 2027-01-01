# -*- coding: utf-8 -*-
# v1058: multi-variant connect sweep in ONE boot.
# v1057 diff (our post-init state vs LK-inherited) showed: all the LK qusb2
# analogue tuning survived our init EXCEPT q2[0x84]=0xb3 (LK 0xc3), q2[0xc4]
# lost 0x08->0, plus q2[0xec]=0x82; the qscratch "VBUS override" register
# (wr 0x10/0x30 alias -> same reg, 0x11100000) and d3 diffs (ENBLSLPM bit,
# GUSB3PIPECTL bit17, DCFG speed FS vs SS).
# Instead of one-delta-per-flash, v1058 walks 6 deltas in a single boot,
# ~2.4 s each, recording GEVNTCOUNT/DSTS per step in g0245d_ud_sw[] (dumped
# via the RATS snapshot at stash) + host usbwatch timestamps cross-check:
#   S0 baseline
#   S1 wr 0x10/0x30 = 0  (drop the VBUS-override bits, like LK)
#   S2 S1 + GUSB2PHYCFG0 |= 1<<8 (ENBLSLPM=1, like LK 0x2500)
#   S3 S2 + GUSB3PIPECTL0 &= ~(1<<17) (like LK 0x030c0002)
#   S4 S3 + q2[0x84]=0xc3, q2[0xc4]=0x08 (LK values)
#   S5 S4 + DCFG.DEVSPEED=4 (like LK) with soft disconnect/reconnect
ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
src = open(ARM, "r", encoding="utf-8").read()

if "v1058: multi-variant connect sweep" in src:
    print("PATCH1058 SKIP: already applied")
    raise SystemExit(0)

# ---- 1: global sweep log --------------------------------------------------
OLD1 = "unsigned int g0245d_ud_pv[80];\n"
assert src.count(OLD1) == 1, "OLD1 count %d" % src.count(OLD1)
NEW1 = ("unsigned int g0245d_ud_pv[80];\n"
        "unsigned int g0245d_ud_sw[16];\n")
src = src.replace(OLD1, NEW1)

# ---- 2: sweep before stage 0x0a -------------------------------------------
OLD2 = "\tg0245d_ud_stage = 0x0au;\nstash:\n"
assert src.count(OLD2) == 1, "OLD2 count %d" % src.count(OLD2)

SWEEP = (
"\t/* v1058: multi-variant connect sweep (one boot, 6 deltas).\n"
"\t   Each step applies one delta vs our current config, waits ~2.4 s\n"
"\t   and records GEVNTCOUNT/DSTS in g0245d_ud_sw[] (dumped by the\n"
"\t   RATS snapshot); host usbwatch timestamps cross-check.\n"
"\t   S0 baseline | S1 wr=0 (drop VBUS override) | S2 +ENBLSLPM=1 |\n"
"\t   S3 +GUSB3PIPECTL.SUSPHY=0 | S4 +q2[0x84]=c3,q2[0xc4]=08 |\n"
"\t   S5 +DCFG.DEVSPEED=4 (SS, like LK) with soft reconnect. */\n"
"\t{\n"
"\t\tunsigned int si, sj, ev0, ev1, ds2;\n"
"\n"
"\t\tg0245d_ud_sw[0] = 0xc0de1058u;\n"
"\t\tfor (si = 0u; si < 6u; si++) {\n"
"\t\t\tif (si == 1u) {\n"
"\t\t\t\tif (wr != 0) {\n"
"\t\t\t\t\twr[0x10 / 4] = 0u;\n"
"\t\t\t\t\twr[0x30 / 4] = 0u;\n"
"\t\t\t\t}\n"
"\t\t\t} else if (si == 2u) {\n"
"\t\t\t\td3[0xc200 / 4] |= (1u << 8);\n"
"\t\t\t} else if (si == 3u) {\n"
"\t\t\t\td3[0xc2c0 / 4] &= ~(1u << 17);\n"
"\t\t\t} else if (si == 4u) {\n"
"\t\t\t\tif (q2 != 0) {\n"
"\t\t\t\t\tq2[0x84 / 4] = 0xc3u;\n"
"\t\t\t\t\tq2[0xc4 / 4] = 0x08u;\n"
"\t\t\t\t}\n"
"\t\t\t} else if (si == 5u) {\n"
"\t\t\t\tv = d3[0xc704 / 4];\n"
"\t\t\t\td3[0xc704 / 4] = v & ~(1u << 31);\n"
"\t\t\t\t__asm__ volatile(\"dsb sy\");\n"
"\t\t\t\tg0245d_ud_ms(50);\n"
"\t\t\t\tds2 = d3[0xc700 / 4];\n"
"\t\t\t\td3[0xc700 / 4] = (ds2 & ~7u) | 4u;\n"
"\t\t\t\t__asm__ volatile(\"dsb sy\");\n"
"\t\t\t\td3[0xc704 / 4] = v | (1u << 31);\n"
"\t\t\t}\n"
"\t\t\t__asm__ volatile(\"dsb sy\");\n"
"\t\t\tev0 = d3[0xc40c / 4];\n"
"\t\t\tfor (sj = 0u; sj < 24u; sj++) {\n"
"\t\t\t\tg0245d_ud_ms(100);\n"
"\t\t\t\tif (d3[0xc40c / 4] != ev0) {\n"
"\t\t\t\t\tbreak;\n"
"\t\t\t\t}\n"
"\t\t\t}\n"
"\t\t\tev1 = d3[0xc40c / 4];\n"
"\t\t\tg0245d_ud_sw[1u + si] = ((ev1 != ev0) ? 0x8000u : 0u) |\n"
"\t\t\t    ((ev1 & 0xffu) << 16) | (d3[0xc70c / 4] & 0xffffu);\n"
"\t\t\tg0245d_ud_sw[9u + si] = d3[0xc704 / 4];\n"
"\t\t\tif (ev1 != ev0) {\n"
"\t\t\t\tbreak;\n"
"\t\t\t}\n"
"\t\t}\n"
"\t\tg0245d_ud_sw[15] = 0xa5800000u;\n"
"\t}\n")
src = src.replace(OLD2, SWEEP + OLD2)

# ---- 3: append sw[] to the RATS snapshot ----------------------------------
OLD3 = "\t\t\tnd[218] = 0x6c616e64u; /* 'dnal' */\n"
assert src.count(OLD3) == 1, "OLD3 count %d" % src.count(OLD3)
NEW3 = (OLD3 +
        "\t\t\tfor (nk = 0u; nk < 16u; nk++) {\n"
        "\t\t\t\tnd[219u + nk] = g0245d_ud_sw[nk];\n"
        "\t\t\t}\n")
src = src.replace(OLD3, NEW3)

open(ARM, "w", encoding="utf-8").write(src)
print("PATCH1058 OK: 6-step connect sweep + sw[] in RATS dump")
