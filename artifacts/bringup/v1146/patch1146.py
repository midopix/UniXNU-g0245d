# -*- coding: utf-8 -*-
# v1146: dead-gate rescue. The AppleImage4 nonce-manager gate is closed at
# tick 93 by a boot kernel_task thread and never opened -> launchd blocks
# forever in gate_wait (sysctl img4.ignition_blob). For the launchd thread
# only: if the holder is a kernel_task thread sitting in TH_WAIT, steal the
# gate (gate_steal) and return GATE_HANDOFF so the caller continues.
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = T + "/osfmk/arm/arm_init.c"
LK  = T + "/osfmk/kern/locks.c"
def rd(p): return open(p, "r", encoding="utf-8").read()
def wr(p, s): open(p, "w", encoding="utf-8").write(s)

a = rd(ARM)
if "g0245d_gw_rescue_n" not in a:
    anchor = "unsigned int g0245d_nth_lockw0;\n"
    assert a.count(anchor) == 1, "glob anchor=%d" % a.count(anchor)
    a = a.replace(anchor, anchor +
        "/* g0245d v1146: dead-gate rescue counters/values. */\n"
        "unsigned int g0245d_gw_rescue_n;\n"
        "unsigned long long g0245d_gw_rescue_g, g0245d_gw_rescue_h;\n")
    wr(ARM, a); print("arm ok")

s = rd(LK)
if "g0245d v1146" not in s:
    anc = "\n\t{ /* g0245d v1141: launchd thread's gate_wait backtrace */"
    assert s.count(anc) == 1, "gw anc=%d" % s.count(anc)
    blk = (
        "\n\t{ /* g0245d v1146: dead-gate rescue (launchd thread only) */\n"
        "\t  extern unsigned long long g0245d_p1_nthr64;\n"
        "\t  extern unsigned int g0245d_gw_rescue_n;\n"
        "\t  extern unsigned long long g0245d_gw_rescue_g, g0245d_gw_rescue_h;\n"
        "\t  extern task_t kernel_task;\n"
        "\t  if (g0245d_p1_nthr64 != 0ULL &&\n"
        "\t      (unsigned long long)(unsigned long)(void *)current_thread() ==\n"
        "\t          g0245d_p1_nthr64) {\n"
        "\t\t  unsigned long long _sdv =\n"
        "\t\t      (unsigned long long)gate->gt_data;\n"
        "\t\t  thread_t _h = (thread_t)(unsigned long)(_sdv & ~0x3ULL);\n"
        "\t\t  if (_h != NULL && _h != current_thread() &&\n"
        "\t\t      (unsigned long long)(unsigned long)(void *)\n"
        "\t\t          get_threadtask(_h) ==\n"
        "\t\t      (unsigned long long)(unsigned long)(void *)kernel_task &&\n"
        "\t\t      ((unsigned int)_h->state & 0x1u) != 0) {\n"
        "\t\t\t  g0245d_gw_rescue_g =\n"
        "\t\t\t      (unsigned long long)(unsigned long)(void *)gate;\n"
        "\t\t\t  g0245d_gw_rescue_h = _sdv;\n"
        "\t\t\t  g0245d_gw_rescue_n++;\n"
        "\t\t\t  gate_steal(gate);\n"
        "\t\t\t  return GATE_HANDOFF;\n"
        "\t\t  }\n"
        "\t  } }\n")
    s = s.replace(anc, blk + anc)
    wr(LK, s); print("locks ok")
print("PATCH1146 DONE")
