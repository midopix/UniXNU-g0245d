# -*- coding: utf-8 -*-
# v1133: v1132 found the death corridor:
#   thread.c (last thread reaped, threadcnt==0) -> proc_exit(bsd_info) ->
#   safety net (P_LEXIT not set: "thread_terminate in a single-threaded proc")
#   -> proc_prepareexit(p, 0) -> task_terminate_internal(task)  [all probes hit]
#   and __mac_syscall("AMFI", 90) returned 103 (ENOPOLICY).
# tkin had n==2; only the LAST call (proc_exit+0xf8) was recorded.  The FIRST
# task_terminate_internal (or whoever killed PID1's only thread) is the killer.
# v1133 records rings (4 deep) with task ptr / caller LR / caller task / tick,
# and at proc_exit compares p with initproc (pid==1 but p!=initproc?!).
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = T + "/osfmk/arm/arm_init.c"
EX  = T + "/bsd/kern/kern_exit.c"
MB  = T + "/security/mac_base.c"
TA  = T + "/osfmk/kern/thread_act.c"
TK  = T + "/osfmk/kern/task.c"
def rd(p): return open(p, "r", encoding="utf-8").read()
def wr(p, s): open(p, "w", encoding="utf-8").write(s)
def rep(s, old, new, tag):
    assert s.count(old) == 1, "%s anchor count=%d" % (tag, s.count(old))
    return s.replace(old, new)

a = rd(ARM)
if "g0245d_pxe_n" not in a:
    old = "unsigned int g0245d_mtrap_n, g0245d_mtrap_last;\n"
    new = old + (
        "/* g0245d v1133: proc_exit vs initproc + termination rings */\n"
        "unsigned int g0245d_pxe_n, g0245d_pxe_plo, g0245d_pxe_plo_hi, g0245d_pxe_initlo, g0245d_pxe_initlo_hi, g0245d_pxe_eq, g0245d_pxe_lr, g0245d_pxe_k;\n"
        "unsigned int g0245d_tkin_rt[4], g0245d_tkin_rl[4], g0245d_tkin_rc[4], g0245d_tkin_rk[4];\n"
        "unsigned int g0245d_ttrm_rt[4], g0245d_ttrm_rl[4], g0245d_ttrm_rk[4];\n"
        "unsigned int g0245d_msx_k;\n")
    a = rep(a, old, new, "arm globals")
    wr(ARM, a); print("arm ok")

e = rd(EX)
if "g0245d_pxe_n" not in e:
    old = "proc_exit(proc_t p)\n{\n\t{ extern unsigned int g0245d_iexit_n, g0245d_iexit_xstat,\n"
    new = ("proc_exit(proc_t p)\n{\n"
        "\t{ extern unsigned int g0245d_pxe_n, g0245d_pxe_plo, g0245d_pxe_plo_hi,\n"
        "\t      g0245d_pxe_initlo, g0245d_pxe_initlo_hi, g0245d_pxe_eq,\n"
        "\t      g0245d_pxe_lr, g0245d_pxe_k, g0245d_hb2;\n"
        "\t  unsigned long _pp = (unsigned long)p;\n"
        "\t  unsigned long _ii = (unsigned long)initproc;\n"
        "\t  g0245d_pxe_n++;\n"
        "\t  g0245d_pxe_plo = (unsigned int)(_pp & 0xffffffffUL);\n"
        "\t  g0245d_pxe_plo_hi = (unsigned int)((_pp >> 32) & 0xffffffffUL);\n"
        "\t  g0245d_pxe_initlo = (unsigned int)(_ii & 0xffffffffUL);\n"
        "\t  g0245d_pxe_initlo_hi = (unsigned int)((_ii >> 32) & 0xffffffffUL);\n"
        "\t  g0245d_pxe_eq = (p == initproc) ? 1u : 0u;\n"
        "\t  g0245d_pxe_lr = (unsigned int)((unsigned long)__builtin_return_address(0) & 0xffffffffUL);\n"
        "\t  g0245d_pxe_k = g0245d_hb2; }\n"
        "\t{ extern unsigned int g0245d_iexit_n, g0245d_iexit_xstat,\n")
    e = rep(e, old, new, "proc_exit pxe")
    wr(EX, e); print("kern_exit ok")

k = rd(TK)
if "g0245d_tkin_rt" not in k:
    old = ("\t{ extern unsigned int g0245d_tkin_n, g0245d_tkin_tlo, g0245d_tkin_same,\n"
        "\t      g0245d_tkin_lr;\n"
        "\t  g0245d_tkin_n++;\n"
        "\t  g0245d_tkin_tlo = (unsigned int)((unsigned long)task & 0xffffffffUL);\n"
        "\t  g0245d_tkin_same = (task == current_task()) ? 1u : 0u;\n"
        "\t  g0245d_tkin_lr = (unsigned int)((unsigned long)\n"
        "\t      __builtin_return_address(0) & 0xffffffffUL); }\n")
    new = ("\t{ extern unsigned int g0245d_tkin_n, g0245d_tkin_tlo, g0245d_tkin_same,\n"
        "\t      g0245d_tkin_lr, g0245d_tkin_rt[4], g0245d_tkin_rl[4],\n"
        "\t      g0245d_tkin_rc[4], g0245d_tkin_rk[4], g0245d_hb2;\n"
        "\t  unsigned int _ti = g0245d_tkin_n & 3u;\n"
        "\t  g0245d_tkin_n++;\n"
        "\t  g0245d_tkin_tlo = (unsigned int)((unsigned long)task & 0xffffffffUL);\n"
        "\t  g0245d_tkin_same = (task == current_task()) ? 1u : 0u;\n"
        "\t  g0245d_tkin_lr = (unsigned int)((unsigned long)\n"
        "\t      __builtin_return_address(0) & 0xffffffffUL);\n"
        "\t  g0245d_tkin_rt[_ti] = g0245d_tkin_tlo;\n"
        "\t  g0245d_tkin_rc[_ti] = (unsigned int)((unsigned long)current_task() & 0xffffffffUL);\n"
        "\t  g0245d_tkin_rl[_ti] = g0245d_tkin_lr;\n"
        "\t  g0245d_tkin_rk[_ti] = g0245d_hb2; }\n")
    k = rep(k, old, new, "tkin ring")
    wr(TK, k); print("task ok")

t = rd(TA)
if "g0245d_ttrm_rt" not in t:
    old = ("\t{ extern unsigned int g0245d_ttrm_n, g0245d_ttrm_tlo, g0245d_ttrm_tklo;\n"
        "\t  g0245d_ttrm_n++;\n"
        "\t  g0245d_ttrm_tlo = (unsigned int)((unsigned long)thread & 0xffffffffUL);\n"
        "\t  g0245d_ttrm_tklo = (unsigned int)((unsigned long)\n"
        "\t      get_threadtask(thread) & 0xffffffffUL); }\n")
    new = ("\t{ extern unsigned int g0245d_ttrm_n, g0245d_ttrm_tlo, g0245d_ttrm_tklo;\n"
        "\t  extern unsigned int g0245d_ttrm_rt[4], g0245d_ttrm_rl[4], g0245d_ttrm_rk[4];\n"
        "\t  extern unsigned int g0245d_hb2;\n"
        "\t  unsigned int _ri = g0245d_ttrm_n & 3u;\n"
        "\t  g0245d_ttrm_n++;\n"
        "\t  g0245d_ttrm_tlo = (unsigned int)((unsigned long)thread & 0xffffffffUL);\n"
        "\t  g0245d_ttrm_tklo = (unsigned int)((unsigned long)\n"
        "\t      get_threadtask(thread) & 0xffffffffUL);\n"
        "\t  g0245d_ttrm_rt[_ri] = g0245d_ttrm_tklo;\n"
        "\t  g0245d_ttrm_rl[_ri] = (unsigned int)((unsigned long)\n"
        "\t      __builtin_return_address(0) & 0xffffffffUL);\n"
        "\t  g0245d_ttrm_rk[_ri] = g0245d_hb2; }\n")
    t = rep(t, old, new, "ttrm ring")
    wr(TA, t); print("thread_act ok")

m = rd(MB)
if "g0245d_msx_k" not in m:
    old = "\t  g0245d_msx_call = (unsigned int)uap->call;\n"
    new = (old +
        "\t  { extern unsigned int g0245d_hb2; extern unsigned int g0245d_msx_k;\n"
        "\t    g0245d_msx_k = g0245d_hb2; }\n")
    m = rep(m, old, new, "msx tick")
    wr(MB, m); print("mac_base ok")

print("PATCH1133 DONE")
