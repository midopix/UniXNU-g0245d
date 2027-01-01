# -*- coding: utf-8 -*-
# v1055: single-variable test #3 + screen marker.
# v1053 (q2[0x210] write restored) and v1054 (old PLL wait restored) both still
# boot WITHOUT the UFS abort / 900E. Remaining v1051-only delta: the dd[]
# "landscape dump" block (writes ~200 words into evva+0x800 and calls
# flush_dcache64(evva, 0x1000, 1)). v1055 disables that block entirely.
# Also: set bit15 of g0245d_usb_vals[0] inside the v1052 qusb2-readback block,
# so the screen shows "0a91 8001" if (and only if) that block really executed.
ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
src = open(ARM, "r", encoding="utf-8").read()

if "v1055: dd dump disabled" in src:
    print("PATCH1055 SKIP: already applied")
    raise SystemExit(0)

# ---- 1: disable the dd dump block -----------------------------------------
OLD1 = ("\tif (ev != 0) {\n"
        "\t\tunsigned int *dd = (unsigned int *)(void *)(evva + 0x800u);\n")
NEW1 = ("\tif (0 /* v1055: dd dump disabled to test 900E causality */) {\n"
        "\t\tunsigned int *dd = (unsigned int *)(void *)(evva + 0x800u);\n")
assert src.count(OLD1) == 1, "OLD1 (dd dump if) count=%d" % src.count(OLD1)
src = src.replace(OLD1, NEW1)

# ---- 2: marker bit inside the v1052 readback block -------------------------
OLD2 = ("\t\tg0245d_usb_vals[8] = q2[0x90 / 4];\n"
        "\t\tg0245d_usb_paint();\n")
NEW2 = ("\t\tg0245d_usb_vals[8] = q2[0x90 / 4];\n"
        "\t\t/* v1055 marker: bit15 of row0 -> screen shows 0a91 8001 if this\n"
        "\t\t   block really ran */\n"
        "\t\tg0245d_usb_vals[0] |= 0x8000u;\n"
        "\t\tg0245d_usb_paint();\n")
assert src.count(OLD2) == 1, "OLD2 (vals[8]+paint) count=%d" % src.count(OLD2)
src = src.replace(OLD2, NEW2)

open(ARM, "w", encoding="utf-8").write(src)
print("PATCH1055 OK: dd dump disabled; usb_vals[0] bit15 marker added")
