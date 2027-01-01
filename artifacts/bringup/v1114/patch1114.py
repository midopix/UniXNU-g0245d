# -*- coding: utf-8 -*-
# v1114: v1113 readout (VID_20261229_180219): sp=0xef603de0 visible on hb head,
# sz=236 again (static temps in report_u/pin_h/pin_d changed NOTHING -> the
# "stack temp" A/B was a red herring), es=92 kl111 sl66.
# SP analysis: 0xef603de0 sits 3552 bytes above the page boundary with only
# ~0x220 used of a fresh stack - NOTHING crosses a page in the report chain.
# The stack-fault theory is dead.  What remains: the breadcrumb stores are
# plain global writes and g0245d_smark can be INLINED - the compiler may sink
# the smark stores across the whole static-buffer build, so "sz=236/231" does
# NOT pin the death to the buffer building; it may be anywhere up to the first
# opaque call - i.e. inside the PAINT: con_fill_row(22)/g0245d_con_putc fb
# writes.  A stalled fb write on msm8996 = exactly the "hangs intermittently"
# class the con_sync comments describe, and it freezes the CPU in the write.
# v1114 makes the breadcrumbs HONEST:
#   1) g0245d_smark: __attribute__((noinline)) + volatile-qualified stores.
#   2) paint-phase markers with real ordering: 240 before con_fill_row(22u),
#      242 after the first painted glyph, 244 before report's con_sync.
# Expected: sz=240 (never 233) => confirmed fb-write stall in fill_row;
#           sz=233 (never 242) => first glyph write stalls; etc.
ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
a = open(ARM, "r", encoding="utf-8").read()
assert "v1114" not in a

# 1) smark: noinline + volatile
old = ("void\ng0245d_smark(unsigned int n, unsigned int z)\n"
       "{\n"
       "\tif (n != 0u && (g0245d_it == 0 || (void *)current_thread() == g0245d_it)) {\n"
       "\t\tg0245d_slast = n;\n\t}\n"
       "\tif (z != 0u && g0245d_sthr != 0 && (void *)current_thread() == g0245d_sthr) {\n"
       "\t\tg0245d_szone = z;\n\t}\n}\n")
assert a.count(old) == 1, "smark=%d" % a.count(old)
new = ("__attribute__((noinline)) void\ng0245d_smark(unsigned int n, unsigned int z)\n"
       "{\n"
       "\tif (n != 0u && (g0245d_it == 0 || (void *)current_thread() == g0245d_it)) {\n"
       "\t\t*(volatile unsigned int *)&g0245d_slast = n;\n\t}\n"
       "\tif (z != 0u && g0245d_sthr != 0 && (void *)current_thread() == g0245d_sthr) {\n"
       "\t\t*(volatile unsigned int *)&g0245d_szone = z;\n\t}\n}\n")
a = a.replace(old, new, 1)

# 2) paint markers in report
old = "\t\tg0245d_con_row = 22u;\n\t\tg0245d_con_col = 0u;\n\t\tg0245d_con_fill_row(22u);\n"
assert a.count(old) == 1, "fillrow=%d" % a.count(old)
new = ("\t\tg0245d_con_row = 22u;\n\t\tg0245d_con_col = 0u;\n"
       "\t\t{ extern void g0245d_smark(unsigned int, unsigned int); g0245d_smark(0u, 240u); }\n"
       "\t\tg0245d_con_fill_row(22u);\n")
a = a.replace(old, new, 1)

old = "\t\tfor (i2 = 0; buf[i2] != 0; i2++) {\n\t\t\tg0245d_con_putc(buf[i2]);\n\t\t}\n"
assert a.count(old) == 1, "putc loop=%d" % a.count(old)
new = ("\t\tfor (i2 = 0; buf[i2] != 0; i2++) {\n"
       "\t\t\tg0245d_con_putc(buf[i2]);\n"
       "\t\t\tif (i2 == 0u) { extern void g0245d_smark(unsigned int, unsigned int); g0245d_smark(0u, 242u); }\n"
       "\t\t}\n")
a = a.replace(old, new, 1)

old = "\t\tg0245d_con_col = scol;\n\t\tg0245d_con_sync();\n"
assert a.count(old) == 1, "sync=%d" % a.count(old)
new = ("\t\tg0245d_con_col = scol;\n"
       "\t\t{ extern void g0245d_smark(unsigned int, unsigned int); g0245d_smark(0u, 244u); }\n"
       "\t\tg0245d_con_sync();\n")
a = a.replace(old, new, 1)

open(ARM, "w", encoding="utf-8").write(a)
print("PATCH1114 DONE")
