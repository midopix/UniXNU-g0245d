# -*- coding: utf-8 -*-
# v1054: single-variable test #2.
# v1053 (restoring the q2[0x210] write) did NOT bring 900E back -> that write
# is not the crash trigger. Next suspect: v1051's PLL-wait rewrite.
# The old (<=v1050) wait accepted  PLL_STATUS(0x38).bit5  OR  q2[0x1a0].bit0
# (the latter is an out-of-range 8998-layout offset; if it read back bit0=1 it
# would exit the wait instantly). v1051 replaced it with a strict 0x38-only
# wait + differential retry. This patch restores the old OR-condition wait
# (dropping the retry and the early pv[26]/pv[27] writes).
ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
src = open(ARM, "r", encoding="utf-8").read()

MARK_START = "\t\tunsigned int cond = 0u; /* 1=SE lock, 2=diff lock */\n"
if src.count(MARK_START) != 1:
    if "/* v1054: revert to the v1050 PLL wait" in src:
        print("PATCH1054 SKIP: already applied")
        raise SystemExit(0)
    raise SystemExit("MARK_START not found: %d" % src.count(MARK_START))

i = src.index(MARK_START)
j = src.index("\t\tif (!ok) {\n\t\t\tg0245d_ud_fail = 0x41u;", i)

REPL = (
    "\t\t/* v1054: revert to the v1050 PLL wait: accept 0x38.bit5 OR\n"
    "\t\t   q2[0x1a0].bit0 (out-of-range 8998 offset) to test whether the\n"
    "\t\t   v1051 PLL-wait rewrite is what silenced the UFS abort / 900E. */\n"
    "\t\t__asm__ volatile(\"isb\\nmrs %0, cntvct_el0\" : \"=r\"(t0));\n"
    "\t\tfor (;;) {\n"
    "\t\t\tif ((q2[0x38 / 4] & (1u << 5)) != 0u ||\n"
    "\t\t\t    (q2[0x1a0 / 4] & 1u) != 0u) {\n"
    "\t\t\t\tok = 1u;\n"
    "\t\t\t\tbreak;\n"
    "\t\t\t}\n"
    "\t\t\t__asm__ volatile(\"isb\\nmrs %0, cntvct_el0\"\n"
    "\t\t\t    : \"=r\"(now));\n"
    "\t\t\tif ((now - t0) >= (300ull * 19200ull)) {\n"
    "\t\t\t\tbreak;\n"
    "\t\t\t}\n"
    "\t\t}\n"
)

src = src[:i] + REPL + src[j:]
open(ARM, "w", encoding="utf-8").write(src)
print("PATCH1054 OK: PLL wait reverted to v1050 OR-condition (0x38.bit5 | 0x1a0.bit0)")
