# -*- coding: utf-8 -*-
# v1134: v1133 proved the "PID1 death" was actually the NORMAL exec task
# switch: XNU's spawn-style exec creates a new_task/new_proc ("exec copy"),
# swaps the identity (initproc = new_proc) and TERMINATES the old task
# (p1_task64 == old task; thread_count 0 is expected).
# The REAL launchd runs in the NEW task and hit __mac_syscall("AMFI", 90)
# -> our v1127 emptied the policy list permanently -> ENOPOLICY(103) ->
# after that launchd made no more syscalls for the rest of the boot.
# v1134:
#  (1) save/clear the MAC policy list only for the exec decision window and
#      RESTORE it right after kauth_proc_label_update_execve() returns, so
#      the ghost AMFI policy answers __mac_syscall again;
#  (2) capture new_task/old_task at proc_exec_switch_task;
#  (3) at the tick-4000 dump walk the NEW task's threads (fall back to old).
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = T + "/osfmk/arm/arm_init.c"
EX  = T + "/bsd/kern/kern_exec.c"
MV  = T + "/security/mac_vfs.c"
def rd(p): return open(p, "r", encoding="utf-8").read()
def wr(p, s): open(p, "w", encoding="utf-8").write(s)
def rep(s, old, new, tag):
    assert s.count(old) == 1, "%s anchor count=%d" % (tag, s.count(old))
    return s.replace(old, new)

# ---- globals --------------------------------------------------------------
a = rd(ARM)
if "g0245d_mpsv_flag" not in a:
    old = "unsigned int g0245d_msx_k;\n"
    new = old + (
        "/* g0245d v1134: exec-window save/restore of the MAC policy list\n"
        " * plus the real (new) task pointer after the exec task switch. */\n"
        "unsigned int g0245d_mpsv_flag, g0245d_mpsv_smax, g0245d_mpsv_midx, g0245d_mpsv_nload;\n"
        "unsigned long long g0245d_mpsv_e[8];\n"
        "unsigned long long g0245d_p1_ntask64, g0245d_p1_otask64;\n"
        "unsigned int g0245d_ntk_n;\n")
    a = rep(a, old, new, "arm globals")
    # dump-time: prefer the NEW task for the thread walk
    old = "\t\t  task_t _gpt = (task_t)(unsigned long)g0245d_p1_task64;\n"
    new = ("\t\t  task_t _gpt;\n"
        "\t\t  { extern unsigned long long g0245d_p1_task64, g0245d_p1_ntask64;\n"
        "\t\t    _gpt = (g0245d_p1_ntask64 != 0ULL) ?\n"
        "\t\t        (task_t)(unsigned long)g0245d_p1_ntask64 :\n"
        "\t\t        (task_t)(unsigned long)g0245d_p1_task64; }\n")
    a = rep(a, old, new, "arm walk task")
    wr(ARM, a); print("arm ok")

# ---- mac_vfs.c: save before the v1127 clear + restore helper --------------
m = rd(MV)
if "g0245d_mpsv_flag" not in m:
    old = "\t  g0245d_pl_n++;\n"
    new = ("\t  { extern unsigned int g0245d_mpsv_flag, g0245d_mpsv_smax,\n"
        "\t      g0245d_mpsv_midx, g0245d_mpsv_nload;\n"
        "\t    extern unsigned long long g0245d_mpsv_e[8];\n"
        "\t    if (g0245d_mpsv_flag != 1u && mac_policy_list.entries != NULL) {\n"
        "\t\t  u_int _si;\n"
        "\t\t  g0245d_mpsv_smax = mac_policy_list.staticmax;\n"
        "\t\t  g0245d_mpsv_midx = mac_policy_list.maxindex;\n"
        "\t\t  g0245d_mpsv_nload = mac_policy_list.numloaded;\n"
        "\t\t  for (_si = 0; _si < 8; _si++) {\n"
        "\t\t\t  g0245d_mpsv_e[_si] =\n"
        "\t\t\t      (unsigned long long)(unsigned long)(void *)\n"
        "\t\t\t      mac_policy_list.entries[_si].mpc;\n"
        "\t\t  }\n"
        "\t\t  g0245d_mpsv_flag = 1u;\n"
        "\t    } }\n" + old)
    m = rep(m, old, new, "mv save")
    old = "\terror = 0; /* g0245d v1127: this board runs no exec MAC policies */\n\t*labelupdateerror = error;\n\tVFS_KERNEL_DEBUG_END1(27, vp);\n}\n"
    new = (old +
        "\n/* g0245d v1134: put the MAC policy list back after the exec label\n"
        " * decision window, so later __mac_syscall(\"AMFI\", ...) reaches the\n"
        " * ghost policies instead of ENOPOLICY. */\n"
        "void\n"
        "g0245d_mpsv_restore(void)\n"
        "{\n"
        "\t{ extern unsigned int g0245d_mpsv_flag, g0245d_mpsv_smax,\n"
        "\t    g0245d_mpsv_midx, g0245d_mpsv_nload;\n"
        "\t  extern unsigned long long g0245d_mpsv_e[8];\n"
        "\t  if (g0245d_mpsv_flag == 1u) {\n"
        "\t\t  u_int i;\n"
        "\t\t  for (i = 0; i < 8; i++) {\n"
        "\t\t\t  mac_policy_list.entries[i].mpc =\n"
        "\t\t\t      (struct mac_policy_conf *)(unsigned long)\n"
        "\t\t\t      g0245d_mpsv_e[i];\n"
        "\t\t  }\n"
        "\t\t  mac_policy_list.staticmax = g0245d_mpsv_smax;\n"
        "\t\t  mac_policy_list.maxindex = g0245d_mpsv_midx;\n"
        "\t\t  mac_policy_list.numloaded = g0245d_mpsv_nload;\n"
        "\t\t  mac_policy_list.freehint = 0;\n"
        "\t\t  g0245d_mpsv_flag = 2u;\n"
        "\t  } }\n"
        "}\n")
    m = rep(m, old, new, "mv restore fn")
    wr(MV, m); print("mac_vfs ok")

# ---- kern_exec.c: restore after label update + capture tasks -------------
e = rd(EX)
if "g0245d_mpsv_restore" not in e:
    old = ("\t\t\t    &label_update_return);\n"
        "\t\t\tthread_enable_send_importance(thread, FALSE);\n")
    new = (old +
        "\t\t\t{ extern void g0245d_mpsv_restore(void);\n"
        "\t\t\t  g0245d_mpsv_restore(); }\n")
    e = rep(e, old, new, "exec restore")
if "g0245d_p1_ntask64" not in e:
    old = "\tp = proc_exec_switch_task(current_proc(), p, old_task, new_task, imgp->ip_new_thread, &inherit);\n"
    new = ("\t{ extern unsigned long long g0245d_p1_ntask64, g0245d_p1_otask64;\n"
        "\t  extern unsigned int g0245d_ntk_n;\n"
        "\t  g0245d_p1_ntask64 = (unsigned long long)(unsigned long)(void *)new_task;\n"
        "\t  g0245d_p1_otask64 = (unsigned long long)(unsigned long)(void *)old_task;\n"
        "\t  g0245d_ntk_n++; }\n" + old)
    _c = e.count(old)
    assert _c == 2, "exec switch tasks anchor count=%d" % _c
    e = e.replace(old, new)
    wr(EX, e); print("kern_exec ok")

print("PATCH1134 DONE")
