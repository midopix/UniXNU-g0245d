# -*- coding: utf-8 -*-
# v1141: launchd thread blocks once in gate_wait (gate 0x...3a80, never woken).
# Grab the frame-pointer chain at gate_wait entry (filtered to the launchd
# thread) so we can see WHO called lck_mtx/rw_gate_wait (likely a kext).
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = T + "/osfmk/arm/arm_init.c"
LK  = T + "/osfmk/kern/locks.c"
def rd(p): return open(p, "r", encoding="utf-8").read()
def wr(p, s): open(p, "w", encoding="utf-8").write(s)

# ---- globals ---------------------------------------------------------------
a = rd(ARM)
if "g0245d_nth_bt" not in a:
    old = "\nunsigned int g0245d_nth_blk_lr, g0245d_nth_blk_tick, g0245d_nth_blk_n;\n"
    new = old + (
        "/* g0245d v1141: gate_wait frame chain for the launchd thread. */\n"
        "unsigned long long g0245d_nth_bt[12];\n"
        "unsigned int g0245d_nth_bt_n, g0245d_nth_bt_tick;\n"
        "unsigned long long g0245d_nth_gate64;\n"
        "unsigned long long g0245d_nth_gate_w[4];\n")
    assert a.count(old) == 1, "glob anchor=%d" % a.count(old)
    a = a.replace(old, new)
    wr(ARM, a); print("arm globals ok")

# ---- gate_wait entry probe --------------------------------------------------
s = rd(LK)
if "g0245d v1141" not in s:
    anchor = "\ngate_wait(gate_t* gate,\n    wait_interrupt_t interruptible,"
    idx = s.find(anchor)
    assert idx > 0, "gate_wait signature not found"
    j0 = s.find("\n{\n", idx)
    assert j0 > 0, "gate_wait brace not found"
    c = 1
    probe = (
        "\n\t{ /* g0245d v1141: launchd thread's gate_wait backtrace */\n"
        "\t  extern unsigned long long g0245d_p1_nthr64;\n"
        "\t  if (g0245d_p1_nthr64 != 0ULL &&\n"
        "\t      (unsigned long long)(unsigned long)(void *)current_thread() ==\n"
        "\t      g0245d_p1_nthr64) {\n"
        "\t\t  extern unsigned long long g0245d_nth_gate64;\n"
        "\t\t  extern unsigned long long g0245d_nth_gate_w[4];\n"
        "\t\t  g0245d_nth_gate64 =\n"
        "\t\t      (unsigned long long)(unsigned long)(void *)gate;\n"
        "\t\t  g0245d_nth_gate_w[0] = gate->gt_data;\n"
        "\t\t  g0245d_nth_gate_w[1] =\n"
        "\t\t      (unsigned long long)(unsigned long)(void *)gate->gt_turnstile;\n"
        "\t\t  g0245d_nth_gate_w[2] = gate->gt_flags;\n"
        "\t  } }\n"
        "\n\t{ /* g0245d v1141: frame chain */\n"
        "\t  extern unsigned long long g0245d_p1_nthr64;\n"
        "\t  if (g0245d_p1_nthr64 != 0ULL &&\n"
        "\t      (unsigned long long)(unsigned long)(void *)current_thread() ==\n"
        "\t      g0245d_p1_nthr64) {\n"
        "\t\t  extern unsigned long long g0245d_nth_bt[12];\n"
        "\t\t  extern unsigned int g0245d_nth_bt_n, g0245d_nth_bt_tick;\n"
        "\t\t  extern unsigned int g0245d_tick_raw;\n"
        "\t\t  unsigned long long *_fp =\n"
        "\t\t      (unsigned long long *)__builtin_frame_address(0);\n"
        "\t\t  unsigned long long _lo =\n"
        "\t\t      (unsigned long long)(unsigned long)_fp;\n"
        "\t\t  int _i;\n"
        "\t\t  g0245d_nth_bt_n = 0;\n"
        "\t\t  g0245d_nth_bt_tick = g0245d_tick_raw;\n"
        "\t\t  for (_i = 0; _i < 12; _i++) {\n"
        "\t\t\t  unsigned long long _lr, _nf, _cfa;\n"
        "\t\t\t  _cfa = (unsigned long long)(unsigned long)_fp;\n"
        "\t\t\t  if ((_cfa & 0x3fULL) != 0) break;\n"
        "\t\t\t  if (_cfa < (_lo & ~0x7fffULL) ||\n"
        "\t\t\t      _cfa > ((_lo & ~0x7fffULL) + 0x8000ULL)) break;\n"
        "\t\t\t  _lr = _fp[1];\n"
        "\t\t\t  _nf = _fp[0];\n"
        "\t\t\t  if ((_lr >> 48) != 0xffffULL) break;\n"
        "\t\t\t  g0245d_nth_bt[_i] = _lr;\n"
        "\t\t\t  g0245d_nth_bt_n = (unsigned int)(_i + 1);\n"
        "\t\t\t  if (_nf <= _cfa) break;\n"
        "\t\t\t  _fp = (unsigned long long *)_nf;\n"
        "\t\t  }\n"
        "\t  } }\n")
    insert_at = j0 + 3
    s = s[:insert_at] + probe + s[insert_at:]
    assert s.count("g0245d v1141") == 2, "probe count=%d" % s.count("g0245d v1141")
    print("gate_wait probed at char", insert_at)
    wr(LK, s)

print("PATCH1141 DONE")
