# -*- coding: utf-8 -*-
# v1118 - v1117 fixes kept; add a deliberate panic at tick 2500 so the
# machine drops into the 900E crash-dump port and we can read the whole
# instrumentation window (it_ra chain, blk_con, p1_* fault records, all
# counters) via SAHARA.
#
# Why: v1117 cured the stack livelock (iF=0, s=109:45) but PID1 still never
# reaches step(30) after ktok(126) (e stays 126 for 17+ min while the
# scheduler cycles other threads at ~5 blocks/s).  The panel has no room for
# the wait-event details; the 900E window has them all.
ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"

a = open(ARM, "r", encoding="utf-8").read()
old = ("\tg0245d_con_row = srow;\n"
       "\tg0245d_con_col = scol;\n"
       "\tg0245d_con_sync();\n"
       "\tg0245d_tick_busy = 0;\n")
assert a.count(old) == 1, "tick tail anchor=%d" % a.count(old)
new = ("\tg0245d_con_row = srow;\n"
       "\tg0245d_con_col = scol;\n"
       "\tg0245d_con_sync();\n"
       "\t{ /* g0245d v1118: deliberate crash-dump once the boot has settled,\n"
       "\t   * so the full instrumentation window can be read via 900E. */\n"
       "\t  if (g0245d_tick_n == 2500u) {\n"
       "\t\tpanic(\"g0245d v1118 deliberate dump\");\n"
       "\t  } }\n"
       "\tg0245d_tick_busy = 0;\n")
a = a.replace(old, new, 1)
open(ARM, "w", encoding="utf-8").write(a)
print("PATCH1118 DONE")
