# -*- coding: utf-8 -*-
# v1142: v1141's frame walk broke at step 0 because the alignment check
# demanded 64B; kernel frames are 16B-aligned. Fix that, and add
# __builtin_frame_address(1)/__builtin_return_address(1) as a direct
# capture of the caller-of-caller (the kext that called lck_*_gate_wait).
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = T + "/osfmk/arm/arm_init.c"
LK  = T + "/osfmk/kern/locks.c"
def rd(p): return open(p, "r", encoding="utf-8").read()
def wr(p, s): open(p, "w", encoding="utf-8").write(s)

# ---- globals ---------------------------------------------------------------
a = rd(ARM)
if "g0245d_nth_ret1" not in a:
    old = "unsigned long long g0245d_nth_gate_w[4];\n"
    new = old + (
        "/* g0245d v1142: direct caller-of-caller capture in gate_wait. */\n"
        "unsigned long long g0245d_nth_ret1, g0245d_nth_fp1;\n")
    assert a.count(old) == 1, "glob anchor=%d" % a.count(old)
    a = a.replace(old, new)
    wr(ARM, a); print("arm globals ok")

# ---- locks.c fixes ---------------------------------------------------------
s = rd(LK)
assert s.count("g0245d v1141") == 2, "v1141 probes missing: %d" % s.count("g0245d v1141")

# (a) alignment 64B -> 16B
old = "if ((_cfa & 0x3fULL) != 0) break;"
assert s.count(old) == 1, "align anchor=%d" % s.count(old)
s = s.replace(old, "if ((_cfa & 0xfULL) != 0) break;")

# (b) stack range check: allow -0x4000..+0x8000 around _lo
old = ("\t\t\t  if (_cfa < (_lo & ~0x7fffULL) ||\n"
       "\t\t\t      _cfa > ((_lo & ~0x7fffULL) + 0x8000ULL)) break;\n")
assert s.count(old) == 1, "range anchor=%d" % s.count(old)
s = s.replace(old, ("\t\t\t  if (_cfa < (_lo - 0x4000ULL) ||\n"
                    "\t\t\t      _cfa > (_lo + 0xc000ULL)) break;\n"))

# (c) in the gate-facts block, store fp1 + ret1
old = "\t\t  g0245d_nth_gate_w[2] = gate->gt_flags;\n"
assert s.count(old) == 1, "gt_flags anchor=%d" % s.count(old)
s = s.replace(old, old + (
    "\t\t  extern unsigned long long g0245d_nth_ret1, g0245d_nth_fp1;\n"
    "\t\t  g0245d_nth_fp1 =\n"
    "\t\t      (unsigned long long)(unsigned long)__builtin_frame_address(1);\n"
    "\t\t  g0245d_nth_ret1 =\n"
    "\t\t      (unsigned long long)(unsigned long)__builtin_return_address(1);\n"))

wr(LK, s)
print("locks.c patched")
print("PATCH1142 DONE")
