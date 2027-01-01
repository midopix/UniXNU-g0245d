# -*- coding: utf-8 -*-
# v1132: v1131 changed the picture: PID1's task (0xfffffff5_38e6e4a0) really has
# thread_count==0 and an EMPTY threads queue at tick 4000 -- yet no signal, no
# exception-triage, no proc_exit was ever recorded.  And the BSD syscall ring
# says the very last BSD syscall was 202 (__mac_syscall, the Sandbox init),
# which in our policy-cleared kernel returns ENOPOLICY.
# So who removed the thread?  Probes for every termination funnel:
#   - handle_svc: record every SVC trap_no (negative = mach traps; BSD ring
#     only saw BSD syscalls, a mach trap was invisible)
#   - __mac_syscall: final error / call / policy name
#   - thread_terminate_internal (+ last LR), thread_terminate
#   - task_terminate_internal (+ LR)
#   - proc_prepareexit (+ pid, rv, LR)
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = T + "/osfmk/arm/arm_init.c"
EX  = T + "/bsd/kern/kern_exit.c"
MB  = T + "/security/mac_base.c"
TA  = T + "/osfmk/kern/thread_act.c"
TK  = T + "/osfmk/kern/task.c"
SL  = T + "/osfmk/arm64/sleh.c"
def rd(p): return open(p, "r", encoding="utf-8").read()
def wr(p, s): open(p, "w", encoding="utf-8").write(s)
def rep(s, old, new, tag, n=1):
    c = s.count(old)
    assert c == n, "%s anchor count=%d" % (tag, c)
    return s.replace(old, new)

# ---- globals in arm_init.c ------------------------------------------------
a = rd(ARM)
if "g0245d_msx_n" not in a:
    old = "unsigned int  g0245d_iexit_n, g0245d_iexit_xstat, g0245d_iexit_rns, g0245d_iexit_rcode;\n"
    decl = (old +
        "/* g0245d v1132: who removed PID1's thread? */\n"
        "unsigned int g0245d_msx_n, g0245d_msx_err, g0245d_msx_call;\n"
        "char g0245d_msx_name[16];\n"
        "unsigned int g0245d_ttrm_n, g0245d_ttrm_tlo, g0245d_ttrm_tklo;\n"
        "unsigned int g0245d_ttin_n, g0245d_ttin_tlo, g0245d_ttin_tklo, g0245d_ttin_tcnt, g0245d_ttin_lr;\n"
        "unsigned int g0245d_tkin_n, g0245d_tkin_tlo, g0245d_tkin_same, g0245d_tkin_lr;\n"
        "unsigned int g0245d_ppxe_n, g0245d_ppxe_pid, g0245d_ppxe_rv, g0245d_ppxe_rsn, g0245d_ppxe_lr;\n"
        "unsigned long long g0245d_mtrap_ring[8];\n"
        "unsigned int g0245d_mtrap_n, g0245d_mtrap_last;\n")
    a = rep(a, old, decl, "arm globals")
    wr(ARM, a); print("arm ok")

# ---- handle_svc: record ALL trap numbers ----------------------------------
s = rd(SL)
if "g0245d_mtrap_ring" not in s:
    old = "\t  { extern void g0245d_svc_count(void); g0245d_svc_count(); }\n"
    new = (old +
        "\t  { extern unsigned long long g0245d_mtrap_ring[8];\n"
        "\t    extern unsigned int g0245d_mtrap_n, g0245d_mtrap_last;\n"
        "\t    g0245d_mtrap_ring[g0245d_mtrap_n & 7] =\n"
        "\t        (unsigned long long)(unsigned int)trap_no;\n"
        "\t    g0245d_mtrap_n++;\n"
        "\t    g0245d_mtrap_last = (unsigned int)trap_no; }\n")
    s = rep(s, old, new, "sleh svc_count")
    wr(SL, s); print("sleh ok")

# ---- __mac_syscall: final verdict -----------------------------------------
m = rd(MB)
if "g0245d_msx_n" not in m:
    old = "done:\n\treturn error;\n}"
    if m.count(old) != 1:
        old = "\t\tmac_policy_list_unbusy();\n\t}\ndone:\n\treturn error;\n}"
    new = ("done:\n"
        "\t{ extern unsigned int g0245d_msx_n, g0245d_msx_err, g0245d_msx_call;\n"
        "\t  extern char g0245d_msx_name[16];\n"
        "\t  unsigned int _mk;\n"
        "\t  g0245d_msx_n++;\n"
        "\t  g0245d_msx_err = (unsigned int)error;\n"
        "\t  g0245d_msx_call = (unsigned int)uap->call;\n"
        "\t  for (_mk = 0; _mk < 12 && target[_mk] != 0; _mk++) {\n"
        "\t      g0245d_msx_name[_mk] = target[_mk];\n"
        "\t  }\n"
        "\t  g0245d_msx_name[_mk] = 0; }\n"
        "\treturn error;\n}")
    if old.startswith("\t\tmac_policy"):
        new = "\t\tmac_policy_list_unbusy();\n\t}\n" + new
    m = rep(m, old, new, "mac_syscall done")
    wr(MB, m); print("mac_base ok")

# ---- thread_act.c: thread_terminate_internal + thread_terminate -----------
t = rd(TA)
if "g0245d_ttin_n" not in t:
    old = "\tkern_return_t           result = KERN_SUCCESS;\n\n\tthread_mtx_lock(thread);\n"
    new = ("\tkern_return_t           result = KERN_SUCCESS;\n\n"
        "\tif (thread != THREAD_NULL) {\n"
        "\t  task_t _ttk = get_threadtask(thread);\n"
        "\t  extern unsigned int g0245d_ttin_n, g0245d_ttin_tlo, g0245d_ttin_tklo,\n"
        "\t      g0245d_ttin_tcnt, g0245d_ttin_lr;\n"
        "\t  g0245d_ttin_n++;\n"
        "\t  g0245d_ttin_tlo = (unsigned int)((unsigned long)thread & 0xffffffffUL);\n"
        "\t  g0245d_ttin_tklo = (unsigned int)((unsigned long)_ttk & 0xffffffffUL);\n"
        "\t  g0245d_ttin_tcnt = _ttk->thread_count;\n"
        "\t  g0245d_ttin_lr = (unsigned int)((unsigned long)\n"
        "\t      __builtin_return_address(0) & 0xffffffffUL); }\n\n"
        "\tthread_mtx_lock(thread);\n")
    t = rep(t, old, new, "thread_terminate_internal")
if "g0245d_ttrm_n" not in t:
    old = "\ttask = get_threadtask(thread);\n\n\t/* Kernel threads can't be terminated without their own cooperation */\n"
    new = ("\t{ extern unsigned int g0245d_ttrm_n, g0245d_ttrm_tlo, g0245d_ttrm_tklo;\n"
        "\t  g0245d_ttrm_n++;\n"
        "\t  g0245d_ttrm_tlo = (unsigned int)((unsigned long)thread & 0xffffffffUL);\n"
        "\t  g0245d_ttrm_tklo = (unsigned int)((unsigned long)\n"
        "\t      get_threadtask(thread) & 0xffffffffUL); }\n\n" + old)
    t = rep(t, old, new, "thread_terminate")
wr(TA, t); print("thread_act ok")

# ---- task.c: task_terminate_internal --------------------------------------
k = rd(TK)
if "g0245d_tkin_n" not in k:
    old = ("task_terminate_internal(\n"
        "\ttask_t                  task)\n"
        "{\n"
        "\tthread_t                        thread, self;\n")
    new = ("task_terminate_internal(\n"
        "\ttask_t                  task)\n"
        "{\n"
        "\tthread_t                        thread, self;\n"
        "\t{ extern unsigned int g0245d_tkin_n, g0245d_tkin_tlo, g0245d_tkin_same,\n"
        "\t      g0245d_tkin_lr;\n"
        "\t  g0245d_tkin_n++;\n"
        "\t  g0245d_tkin_tlo = (unsigned int)((unsigned long)task & 0xffffffffUL);\n"
        "\t  g0245d_tkin_same = (task == current_task()) ? 1u : 0u;\n"
        "\t  g0245d_tkin_lr = (unsigned int)((unsigned long)\n"
        "\t      __builtin_return_address(0) & 0xffffffffUL); }\n")
    k = rep(k, old, new, "task_terminate_internal")
    wr(TK, k); print("task ok")

# ---- kern_exit.c: proc_prepareexit ----------------------------------------
e = rd(EX)
if "g0245d_ppxe_n" not in e:
    old = ("proc_prepareexit(proc_t p, int rv, boolean_t perf_notify)\n{\n"
        "\tmach_exception_data_type_t code = 0, subcode = 0;\n")
    new = ("proc_prepareexit(proc_t p, int rv, boolean_t perf_notify)\n{\n"
        "\t{ extern unsigned int g0245d_ppxe_n, g0245d_ppxe_pid, g0245d_ppxe_rv,\n"
        "\t      g0245d_ppxe_rsn, g0245d_ppxe_lr;\n"
        "\t  g0245d_ppxe_n++;\n"
        "\t  g0245d_ppxe_pid = (unsigned int)proc_getpid(p);\n"
        "\t  g0245d_ppxe_rv = (unsigned int)rv;\n"
        "\t  g0245d_ppxe_rsn = (p->p_exit_reason != OS_REASON_NULL) ? 1u : 0u;\n"
        "\t  g0245d_ppxe_lr = (unsigned int)((unsigned long)\n"
        "\t      __builtin_return_address(0) & 0xffffffffUL); }\n"
        "\tmach_exception_data_type_t code = 0, subcode = 0;\n")
    e = rep(e, old, new, "proc_prepareexit")
    wr(EX, e); print("kern_exit ok")

print("PATCH1132 DONE")
