# -*- coding: utf-8 -*-
# v1128: v1127 showed exec security checks PASS (ps_mac=0, ps_pss_err=0,
# sk_has=0) and the 900E window was our own tick-400 "deliberate dump"
# (g0245d v1119).  launchd is alive in user mode (pid1 page-in faults handled,
# copyinstr demand faults normal).  Move the deliberate dump 10x later
# (tick 400 -> 4000) so a healthy boot keeps running; if anything panics
# naturally in between, the window still opens and shows the same probes.
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = T + "/osfmk/arm/arm_init.c"
s = open(ARM, "r", encoding="utf-8").read()
old = "if (g0245d_tick_n == 400u) {"
assert s.count(old) == 1, "tick anchor: %d" % s.count(old)
s = s.replace(old, "if (g0245d_tick_n == 4000u) { /* g0245d v1128: was 400 */", 1)
open(ARM, "w", encoding="utf-8").write(s)
print("PATCH1128 DONE")
