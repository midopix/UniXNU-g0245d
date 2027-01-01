# -*- coding: utf-8 -*-
# v1052: (1) drop the GUCTL1 bit26 write (LK never sets it; LK GUCTL1=0x000c0002),
#        (2) re-purpose the 9 on-screen value rows to qusb2 readbacks so the
#            PHY state is readable from a photo (no 900E needed).
ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
src = open(ARM, "r", encoding="utf-8").read()

# ---- 1: drop GUCTL1 bit26 --------------------------------------------------
OLD1 = ('\t/* GUCTL1: force 20 clock for 30 clock (DWC_usb3 >=290A, HS/FS mode) */\n'
        '\tv = d3[0xc11c / 4];\n'
        '\tv |= (1u << 26);\n'
        '\td3[0xc11c / 4] = v;\n')
NEW1 = ('\t/* v1052: GUCTL1 bit26 (DEV_FORCE_20_CLK_FOR_30_CLK) write dropped.\n'
        '\t   The bootloader working config leaves GUCTL1 = 0x000c0002 and LK\n'
        '\t   never sets bit26 on this 2.70a core. */\n')
assert src.count(OLD1) == 1, "OLD1 (GUCTL1 bit26 block) not found"
src = src.replace(OLD1, NEW1)

# ---- 2: screen shows qusb2 readbacks after the dump ------------------------
OLD2 = ('\t\tflush_dcache64((addr64_t)evva, 0x1000u, 1);\n'
        '\t}\n'
        '}\n'
        '\n'
        'unsigned int g0245d_ud_stage;\n')
NEW2 = ('\t\tflush_dcache64((addr64_t)evva, 0x1000u, 1);\n'
        '\t}\n'
        '\t/* v1052: put the qusb2 readbacks on the screen (photo-readable) */\n'
        '\tif (q2 != 0) {\n'
        '\t\textern unsigned int g0245d_usb_vals[9];\n'
        '\n'
        '\t\tg0245d_usb_vals[1] = q2[0x38 / 4];\n'
        '\t\tg0245d_usb_vals[2] = q2[0x04 / 4];\n'
        '\t\tg0245d_usb_vals[3] = q2[0xb4 / 4];\n'
        '\t\tg0245d_usb_vals[4] = q2[0x80 / 4];\n'
        '\t\tg0245d_usb_vals[5] = q2[0x8c / 4];\n'
        '\t\tg0245d_usb_vals[6] = q2[0x9c / 4];\n'
        '\t\tg0245d_usb_vals[7] = q2[0xbc / 4];\n'
        '\t\tg0245d_usb_vals[8] = q2[0x90 / 4];\n'
        '\t\tg0245d_usb_paint();\n'
        '\t}\n'
        '}\n'
        '\n'
        'unsigned int g0245d_ud_stage;\n')
assert src.count(OLD2) == 1, "OLD2 (stash tail) not found"
src = src.replace(OLD2, NEW2)

# ---- 3: relabel the 9 rows ------------------------------------------------
OLD3 = ('\tstatic const char *nm[9] = {\n'
        '\t\t"dsts ", "dctl ", "gctl ", "phycf", "snps ",\n'
        '\t\t"stcfg", "dcfg0", "xcfg0", "evcnt "\n'
        '\t};\n')
NEW3 = ('\tstatic const char *nm[9] = {\n'
        '\t\t"stgf ", "plls ", "pltst", "pwrd ", "tune1",\n'
        '\t\t"tune4", "test2", "intrc", "tune5"\n'
        '\t};\n')
assert src.count(OLD3) == 1, "OLD3 (nm labels) not found"
src = src.replace(OLD3, NEW3)

open(ARM, "w", encoding="utf-8").write(src)
print("PATCH1052 OK: GUCTL1 bit26 dropped; screen rows -> qusb2 readbacks")
