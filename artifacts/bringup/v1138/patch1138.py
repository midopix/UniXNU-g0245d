# -*- coding: utf-8 -*-
# v1138: v1137 proved the walk loop is the crasher (dump_ran=0 with the nth
# deref disabled; thread_count=1 but the queue entry is bogus).
#  (1) disable the walk while-loop (keep p1tc read);
#  (2) per-tick ring: also record the interrupted thread's task pointer,
#      state and continuation, so we can compare the running thread
#      (0x670a78d30 in v1137) against the launchd task/thread pointers.
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = T + "/osfmk/arm/arm_init.c"
def rd(p): return open(p, "r", encoding="utf-8").read()
def wr(p, s): open(p, "w", encoding="utf-8").write(s)

a = rd(ARM)
if "while (0 && _gi < 4" not in a:
    old = "\t\t\twhile (_gi < 4 && _qe != (queue_entry_t)&_gpt->threads) {\n"
    c = a.count(old)
    assert c == 1, "walk while count=%d" % c
    a = a.replace(old, "\t\t\twhile (0 && _gi < 4 && _qe != (queue_entry_t)&_gpt->threads) {\n")
    print("walk loop disabled")

if "g0245d_run_task4" not in a:
    old = "\nunsigned int g0245d_run_k4[4], g0245d_run_i;\n"
    new = old + (
        "\nunsigned long long g0245d_run_task4[4];\n"
        "unsigned int g0245d_run_state4[4], g0245d_run_cont4[4];\n")
    assert a.count(old) == 1, "glob anchor=%d" % a.count(old)
    a = a.replace(old, new)

    old2 = ("\t\t  g0245d_run_thr4[_ri2] =\n"
            "\t\t      (unsigned long long)(unsigned long)(void *)current_thread();\n"
            "\t\t  g0245d_run_k4[_ri2] = g0245d_tick_raw; }\n")
    new2 = ("\t\t  { thread_t _rct = current_thread();\n"
            "\t\t    extern unsigned long long g0245d_run_task4[4];\n"
            "\t\t    extern unsigned int g0245d_run_state4[4], g0245d_run_cont4[4];\n"
            "\t\t    g0245d_run_thr4[_ri2] = (unsigned long long)(unsigned long)(void *)_rct;\n"
            "\t\t    g0245d_run_task4[_ri2] =\n"
            "\t\t        (unsigned long long)(unsigned long)(void *)current_task();\n"
            "\t\t    g0245d_run_state4[_ri2] = (unsigned int)_rct->state;\n"
            "\t\t    g0245d_run_cont4[_ri2] =\n"
            "\t\t        (unsigned int)((unsigned long)(void *)_rct->continuation & 0xffffffffUL); }\n"
            "\t\t  g0245d_run_k4[_ri2] = g0245d_tick_raw; }\n")
    assert a.count(old2) == 1, "tick ring anchor=%d" % a.count(old2)
    a = a.replace(old2, new2)
    wr(ARM, a); print("arm ok")

print("PATCH1138 DONE")
