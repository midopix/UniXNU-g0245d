# -*- coding: utf-8 -*-
# v1069: PARK the USB line (v994-v1068), return to the MAIN line.
#   1) arm_init.c g0245d_bp_kick(): no longer call g0245d_usb_probe() /
#      g0245d_usb_paint() -- the whole QMP serdes hunt is parked.
#   2) sleh.c handle_kernel_abort(): publish the abort record
#      (full 64-bit pc/lr/far + esr + counters, both global and pid1)
#      into g0245d_ud_pv[40..56] so the Sahara 900E dump can read it --
#      the panel only ever showed the low 16 bits (C7FC4).
ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
SLEH = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm64/sleh.c"

src = open(ARM, "r", encoding="utf-8").read()
if "v1069: park the USB line" in src:
    print("PATCH1069 SKIP: already applied")
    raise SystemExit(0)

# ---- 1: park the USB probe call --------------------------------------------
OLD_KICK = (
    "void\n"
    "g0245d_bp_kick(void)\n"
    "{\n"
    "\tg0245d_bp_bind();\n"
    "\tg0245d_usb_probe();\n"
    "\tg0245d_usb_paint();\n"
    "}\n"
)
NEW_KICK = (
    "void\n"
    "g0245d_bp_kick(void)\n"
    "{\n"
    "\tg0245d_bp_bind();\n"
    "\t/* v1069: park the USB line (v994-v1068). Back to the main line:\n"
    "\t * the recurring data abort (panel C7FC4) during pid1 exec is\n"
    "\t * the blocker, and its full PC is now published to pv[40..56]. */\n"
    "}\n"
)
n = src.count(OLD_KICK)
assert n == 1, "OLD_KICK count=%d" % n
src = src.replace(OLD_KICK, NEW_KICK)
open(ARM, "w", encoding="utf-8").write(src)
print("PATCH1069 arm_init.c: USB probe parked")

# ---- 2: publish the abort record into pv[40..56] ---------------------------
s = open(SLEH, "r", encoding="utf-8").read()
if "v1069: publish the abort record" in s:
    print("PATCH1069 sleh SKIP: already applied")
    raise SystemExit(0)

anchor = "g0245d_abt_pc = (unsigned long long)get_saved_state_pc(state);"
i = s.find(anchor)
assert i > 0, "anchor not found"
j = s.find("} }\n", i)
assert j > i, "close brace not found"
end = j + len("} }\n")

INSERT = (
    "\t/* v1069: publish the abort record into g0245d_ud_pv[40..56] (slots\n"
    "\t * free now that the USB probe is parked) so Sahara/900E can pull\n"
    "\t * the FULL 64-bit pc/lr/far -- the panel only shows low 16 bits. */\n"
    "\t{ extern unsigned int g0245d_ud_pv[80];\n"
    "\t  extern unsigned long long g0245d_abt_pc, g0245d_abt_lr,\n"
    "\t      g0245d_abt_far;\n"
    "\t  extern unsigned int g0245d_abt_esr, g0245d_abt_n;\n"
    "\t  extern unsigned long long g0245d_p1_pc, g0245d_p1_lr,\n"
    "\t      g0245d_p1_far, g0245d_p1_esr;\n"
    "\t  extern unsigned int g0245d_p1_n;\n"
    "\t  g0245d_ud_pv[40] = 0xa0b71069u;\n"
    "\t  g0245d_ud_pv[41] = (unsigned int)g0245d_abt_pc;\n"
    "\t  g0245d_ud_pv[42] = (unsigned int)(g0245d_abt_pc >> 32);\n"
    "\t  g0245d_ud_pv[43] = (unsigned int)g0245d_abt_lr;\n"
    "\t  g0245d_ud_pv[44] = (unsigned int)(g0245d_abt_lr >> 32);\n"
    "\t  g0245d_ud_pv[45] = (unsigned int)g0245d_abt_far;\n"
    "\t  g0245d_ud_pv[46] = (unsigned int)(g0245d_abt_far >> 32);\n"
    "\t  g0245d_ud_pv[47] = g0245d_abt_esr;\n"
    "\t  g0245d_ud_pv[48] = g0245d_abt_n;\n"
    "\t  g0245d_ud_pv[49] = g0245d_p1_n;\n"
    "\t  g0245d_ud_pv[50] = (unsigned int)g0245d_p1_pc;\n"
    "\t  g0245d_ud_pv[51] = (unsigned int)(g0245d_p1_pc >> 32);\n"
    "\t  g0245d_ud_pv[52] = (unsigned int)g0245d_p1_lr;\n"
    "\t  g0245d_ud_pv[53] = (unsigned int)(g0245d_p1_lr >> 32);\n"
    "\t  g0245d_ud_pv[54] = (unsigned int)g0245d_p1_far;\n"
    "\t  g0245d_ud_pv[55] = (unsigned int)(g0245d_p1_far >> 32);\n"
    "\t  g0245d_ud_pv[56] = (unsigned int)g0245d_p1_esr;\n"
    "\t}\n"
)
s = s[:end] + INSERT + s[end:]
open(SLEH, "w", encoding="utf-8").write(s)
print("PATCH1069 sleh.c: abort record published to pv[40..56]")
