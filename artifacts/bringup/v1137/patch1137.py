# -*- coding: utf-8 -*-
# v1137: v1136 proved the dump block CRASHED inside the v1135 nth-read
# (data abort on the free'd thread struct: p1tc=1 but dump_ran=0, nth
# fields zero -> "nested panic" in the window strings).
#  (1) disable both nthr64 deref guards (never touch that address again);
#  (2) per-tick ring in the timer: which thread was interrupted (4 deep)
#      + total tick count, to see who the CPU actually runs in the quiet
#      3600 ticks (idle? launchd? something else).
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = T + "/osfmk/arm/arm_init.c"
def rd(p): return open(p, "r", encoding="utf-8").read()
def wr(p, s): open(p, "w", encoding="utf-8").write(s)

a = rd(ARM)
if "if (0 && g0245d_p1_nthr64" not in a:
    c = a.count("if (g0245d_p1_nthr64 != 0ULL &&")
    assert c == 2, "nthr guard count=%d" % c
    a = a.replace("if (g0245d_p1_nthr64 != 0ULL &&", "if (0 && g0245d_p1_nthr64 != 0ULL &&")
    print("guards disabled:", c)

if "g0245d_run_thr4" not in a:
    old = ("unsigned int g0245d_ttrm_rth[4];\n")
    new = old + (
        "/* g0245d v1137: per-tick interrupted-thread ring (who runs). */\n"
        "unsigned long long g0245d_run_thr4[4];\n"
        "unsigned int g0245d_run_k4[4], g0245d_run_i;\n")
    assert a.count(old) == 1, "globals anchor=%d" % a.count(old)
    a = a.replace(old, new)

    old2 = "\t\tg0245d_hb2++;\n"
    new2 = (old2 +
        "\t\t{ extern unsigned long long g0245d_run_thr4[4];\n"
        "\t\t  extern unsigned int g0245d_run_k4[4], g0245d_run_i;\n"
        "\t\t  extern unsigned int g0245d_tick_raw;\n"
        "\t\t  unsigned int _ri2 = g0245d_run_i & 3u;\n"
        "\t\t  g0245d_run_i++;\n"
        "\t\t  g0245d_run_thr4[_ri2] =\n"
        "\t\t      (unsigned long long)(unsigned long)(void *)current_thread();\n"
        "\t\t  g0245d_run_k4[_ri2] = g0245d_tick_raw; }\n")
    assert a.count(old2) == 1, "hb2 anchor=%d" % a.count(old2)
    a = a.replace(old2, new2)
    wr(ARM, a); print("arm ok")

print("PATCH1137 DONE")
