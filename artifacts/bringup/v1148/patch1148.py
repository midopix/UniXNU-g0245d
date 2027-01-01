# -*- coding: utf-8 -*-
# v1148: enlarge the dyld exit-reason copy (128 -> 512) so the full
# "Library not loaded ... Reason: tried: ..." text lands in the window.
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = T + "/osfmk/arm/arm_init.c"
EXIT = T + "/bsd/kern/kern_exit.c"

s = open(ARM, "r", encoding="utf-8").read()
a = "char               g0245d_dyld_desc[128];"
assert s.count(a) == 1, s.count(a)
s = s.replace(a, "char               g0245d_dyld_desc[512];")
open(ARM, "w", encoding="utf-8").write(s)
print("arm ok")

s = open(EXIT, "r", encoding="utf-8").read()
b = "extern char g0245d_dyld_desc[128];"
assert s.count(b) == 1
s = s.replace(b, "extern char g0245d_dyld_desc[512];")
c = "while (di < 127 && d[di] != 0) {"
assert s.count(c) == 1
s = s.replace(c, "while (di < 511 && d[di] != 0) {")
open(EXIT, "w", encoding="utf-8").write(s)
print("exit ok")
print("PATCH1148 DONE")
