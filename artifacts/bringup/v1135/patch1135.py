# -*- coding: utf-8 -*-
# v1135: (1) __mac_syscall: a missing MAC policy answers SUCCESS (0) instead
#           of ENOPOLICY(103) -- this board registers no MAC policies, and
#           launchd's AMFI call (call=90) must not stall the boot;
#       (2) capture the exec's new thread pointer (imgp->ip_new_thread) at
#           proc_exec_switch_task and read its fields at the tick-4000 dump
#           (the queue walk found thread_count=1 but 0 queue entries).
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = T + "/osfmk/arm/arm_init.c"
EX  = T + "/bsd/kern/kern_exec.c"
MB  = T + "/security/mac_base.c"
def rd(p): return open(p, "r", encoding="utf-8").read()
def wr(p, s): open(p, "w", encoding="utf-8").write(s)

# ---- (1) mac_base.c: ENOPOLICY -> 0 --------------------------------------
m = rd(MB)
if "g0245d v1135" not in m:
    old = "\ndone:\n\t{ extern unsigned int g0245d_msx_n, g0245d_msx_err, g0245d_msx_call;\n"
    new = ("\n\t{ /* g0245d v1135: no MAC policies on this board -- a missing policy\n"
           "\t   * answers SUCCESS so launchd's AMFI syscall does not stall. */\n"
           "\t  if (error == ENOPOLICY) {\n"
           "\t\t  error = 0;\n"
           "\t  } }\n" + old)
    assert m.count(old) == 1, "mac_base done anchor=%d" % m.count(old)
    m = m.replace(old, new)
    wr(MB, m); print("mac_base ok")

# ---- (2) kern_exec.c: capture the new thread pointer ----------------------
e = rd(EX)
if "g0245d_p1_nthr64" not in e:
    old = ("\t{ extern unsigned long long g0245d_p1_ntask64, g0245d_p1_otask64;\n"
           "\t  extern unsigned int g0245d_ntk_n;\n"
           "\t  g0245d_p1_ntask64 = (unsigned long long)(unsigned long)(void *)new_task;\n")
    new = ("\t{ extern unsigned long long g0245d_p1_ntask64, g0245d_p1_otask64, g0245d_p1_nthr64;\n"
           "\t  extern unsigned int g0245d_ntk_n;\n"
           "\t  g0245d_p1_nthr64 = (unsigned long long)(unsigned long)(void *)imgp->ip_new_thread;\n"
           "\t  g0245d_p1_ntask64 = (unsigned long long)(unsigned long)(void *)new_task;\n")
    c = e.count(old); assert c == 2, "kern_exec nthr anchor=%d" % c
    e = e.replace(old, new)
    wr(EX, e); print("kern_exec ok")

# ---- (3) arm_init.c: globals + dump-time read of the new thread ----------
a = rd(ARM)
if "g0245d_nth_state" not in a:
    old = "unsigned int g0245d_ntk_n;\n"
    new = old + (
        "/* g0245d v1135: the exec's new thread pointer + fields at dump. */\n"
        "unsigned long long g0245d_p1_nthr64;\n"
        "unsigned int g0245d_nth_state, g0245d_nth_pri, g0245d_nth_wres,\n"
        "    g0245d_nth_wev, g0245d_nth_cont, g0245d_nth_upc;\n")
    assert a.count(old) == 1, "arm globals anchor=%d" % a.count(old)
    a = a.replace(old, new)
if "g0245d_nth_state =" not in a:
    old = "\t\t  g0245d_p1th_n = _gi; }\n"
    new = ("\t\t  g0245d_p1th_n = _gi;\n"
           "\t\t  { extern unsigned long long g0245d_p1_nthr64;\n"
           "\t\t    extern unsigned int g0245d_nth_state, g0245d_nth_pri, g0245d_nth_wres,\n"
           "\t\t        g0245d_nth_wev, g0245d_nth_cont, g0245d_nth_upc;\n"
           "\t\t    if (g0245d_p1_nthr64 != 0ULL &&\n"
           "\t\t        (g0245d_p1_nthr64 >> 40ULL) == 0xffffffULL) {\n"
           "\t\t\t    thread_t _gt2 = (thread_t)(unsigned long)g0245d_p1_nthr64;\n"
           "\t\t\t    struct arm_saved_state *_gss2 = find_user_regs(_gt2);\n"
           "\t\t\t    g0245d_nth_state = (unsigned int)_gt2->state;\n"
           "\t\t\t    g0245d_nth_pri = (unsigned int)(unsigned short)_gt2->sched_pri;\n"
           "\t\t\t    g0245d_nth_wres = (unsigned int)_gt2->wait_result;\n"
           "\t\t\t    g0245d_nth_wev = (unsigned int)((unsigned long long)_gt2->wait_event & 0xffffffffUL);\n"
           "\t\t\t    g0245d_nth_cont = (unsigned int)((unsigned long)(void *)_gt2->continuation & 0xffffffffUL);\n"
           "\t\t\t    g0245d_nth_upc = (_gss2 != NULL) ?\n"
           "\t\t\t        (unsigned int)(ml_get_backtrace_pc(_gss2) & 0xffffffffUL) : 0xffffffffu;\n"
           "\t\t    } } }\n")
    assert a.count(old) == 1, "arm dump anchor=%d" % a.count(old)
    a = a.replace(old, new)
    wr(ARM, a); print("arm ok")

print("PATCH1135 DONE")
