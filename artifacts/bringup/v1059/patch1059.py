# -*- coding: utf-8 -*-
# v1059: follow-up on the ONLY responder of the v1058 6-step sweep.
# v1058 result (from evdump-v1058.bin sw[]):
#   S0..S4: GEVNTCOUNT stayed 0, DSTS unchanged (0x00920001) -> no reaction
#   S5 (DCFG.DEVSPEED=4 SS + soft reconnect): DSTS 0x009270dc
#       CONNECTSPD=4, SOFFN 0 -> 0xE1B (3611), DEVCTRLHLT cleared,
#       GEVNTCOUNT still 0, no host PnP event.
# v1059 answers two questions in one boot:
#   P0: SS held 20 s, DSTS/GEVNTCOUNT sampled 5x (is SOFFN really advancing?
#       does the host finally enumerate given more time?)
#   P1: DCFG.DEVSPEED=0 (HS) + reconnect - the standard USB2 speed, NEVER tried
#   P2: HS + GUSB2PHYCFG0.PHYSOFTRST pulse (bit31) - never tried
# sw[] layout (g0245d_ud_sw[40], dumped at nd[219..254]):
#   sw[0]=0xc0de1059, sw[1]=bitmask of phases where GEVNTCOUNT changed,
#   phase p block at sw[2+11p]: [0]=tag 0xA0+p, [1..5]=DSTS samples,
#   [6..10]=GEVNTCOUNT samples.
ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
src = open(ARM, "r", encoding="utf-8").read()

if "v1059:" in src:
    print("PATCH1059 SKIP: already applied")
    raise SystemExit(0)

# ---- 1: enlarge sw[] -------------------------------------------------------
OLD1 = "unsigned int g0245d_ud_sw[16];\n"
assert src.count(OLD1) == 1, "OLD1 count %d" % src.count(OLD1)
src = src.replace(OLD1, "unsigned int g0245d_ud_sw[40];\n")

# ---- 2: replace the whole v1058 sweep block --------------------------------
a = src.find("\t/* v1058: multi-variant connect sweep")
b = src.find("\t\tg0245d_ud_sw[15] = 0xa5800000u;\n\t}\n")
assert a > 0 and b > a, "v1058 block anchors not found (a=%d b=%d)" % (a, b)
end = b + len("\t\tg0245d_ud_sw[15] = 0xa5800000u;\n\t}\n")

NEW2 = (
"\t/* v1059: follow-up on v1058's only responder (DCFG.DEVSPEED=4 / SS).\n"
"\t   P0 SS held 20 s, P1 HS (DEVSPEED=0, never tried), P2 HS +\n"
"\t   GUSB2PHYCFG0.PHYSOFTRST pulse (bit31).  DSTS and GEVNTCOUNT are\n"
"\t   sampled 5x per phase into g0245d_ud_sw[]. */\n"
"\t{\n"
"\t\tunsigned int si, sj, ev0, ds2, slp;\n"
"\t\tstatic const unsigned int ph_ms[5] = {200u, 800u, 2000u, 5000u, 12000u};\n"
"\n"
"\t\tg0245d_ud_sw[0] = 0xc0de1059u;\n"
"\t\tg0245d_ud_sw[1] = 0u;\n"
"\t\tfor (si = 0u; si < 3u; si++) {\n"
"\t\t\tunsigned int base = 2u + si * 11u;\n"
"\n"
"\t\t\tv = d3[0xc704 / 4];\n"
"\t\t\td3[0xc704 / 4] = v & ~(1u << 31);\n"
"\t\t\t__asm__ volatile(\"dsb sy\");\n"
"\t\t\tg0245d_ud_ms(50);\n"
"\t\t\tds2 = d3[0xc700 / 4];\n"
"\t\t\tif (si == 0u) {\n"
"\t\t\t\td3[0xc700 / 4] = (ds2 & ~7u) | 4u;\n"
"\t\t\t} else {\n"
"\t\t\t\td3[0xc700 / 4] = (ds2 & ~7u) | 0u;\n"
"\t\t\t}\n"
"\t\t\tif (si == 2u) {\n"
"\t\t\t\td3[0xc200 / 4] |= (1u << 31);\n"
"\t\t\t\t__asm__ volatile(\"dsb sy\");\n"
"\t\t\t\tg0245d_ud_ms(20);\n"
"\t\t\t\td3[0xc200 / 4] &= ~(1u << 31);\n"
"\t\t\t}\n"
"\t\t\t__asm__ volatile(\"dsb sy\");\n"
"\t\t\td3[0xc704 / 4] = v | (1u << 31);\n"
"\t\t\t__asm__ volatile(\"dsb sy\");\n"
"\n"
"\t\t\tg0245d_ud_sw[base] = 0xa0u + si;\n"
"\t\t\tev0 = d3[0xc40c / 4];\n"
"\t\t\tfor (sj = 0u; sj < 5u; sj++) {\n"
"\t\t\t\tslp = ph_ms[sj];\n"
"\t\t\t\tif (si != 0u && sj == 4u) {\n"
"\t\t\t\t\tslp = 4000u;\n"
"\t\t\t\t}\n"
"\t\t\t\tg0245d_ud_ms(slp);\n"
"\t\t\t\tg0245d_ud_sw[base + 1u + sj] = d3[0xc70c / 4];\n"
"\t\t\t\tg0245d_ud_sw[base + 6u + sj] = d3[0xc40c / 4];\n"
"\t\t\t\tif (d3[0xc40c / 4] != ev0) {\n"
"\t\t\t\t\tg0245d_ud_sw[1] |= (1u << si);\n"
"\t\t\t\t}\n"
"\t\t\t}\n"
"\t\t}\n"
"\t\t/* leave the core in FS, RUN_STOP=1 for the rest of the boot */\n"
"\t\td3[0xc700 / 4] = (d3[0xc700 / 4] & ~7u) | 1u;\n"
"\t\td3[0xc704 / 4] = d3[0xc704 / 4] | (1u << 31);\n"
"\t\t__asm__ volatile(\"dsb sy\");\n"
"\t}\n")

src = src[:a] + NEW2 + src[end:]

# ---- 3: widen the RATS sw[] copy 16 -> 36 ---------------------------------
OLD3 = "\t\t\t\tnd[219u + nk] = g0245d_ud_sw[nk];\n\t\t\t}\n"
assert src.count(OLD3) == 1, "OLD3 count %d" % src.count(OLD3)
i3 = src.find(OLD3)
loop_head = "\t\t\tfor (nk = 0u; nk < 16u; nk++) {\n"
assert src.count(loop_head) == 1, "loop head count %d" % src.count(loop_head)
src = src.replace(loop_head, "\t\t\tfor (nk = 0u; nk < 36u; nk++) {\n")

open(ARM, "w", encoding="utf-8").write(src)
print("PATCH1059 OK: v1059 = SS hold + HS + PHYSOFTRST phases, 36-word sw[] dump")
