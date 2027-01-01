# -*- coding: utf-8 -*-
# v1130: v1129 showed PID1's task with thread_count==0 at dump time:
# launchd's thread terminated ~shortly after first user instructions, with
# no kernel panic.  Catch the cause:
#  - kern_sig.c  psignal_internal: any signal to initproc -> {n,no,flavor}
#  - exception.c exception_triage_thread: exception to PID1 task ->
#        {type, code[0], code[1] subcode, user pc}
#  - kern_exit.c proc_exit: initproc exit -> {xstat, reason ns/code}
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = T + "/osfmk/arm/arm_init.c"
KS  = T + "/bsd/kern/kern_sig.c"
EXC = T + "/osfmk/kern/exception.c"
KX  = T + "/bsd/kern/kern_exit.c"
def rd(p): return open(p, "r", encoding="utf-8").read()
def wr(p, s): open(p, "w", encoding="utf-8").write(s)

a = rd(ARM)
if "g0245d_isig_n" not in a:
    old = "unsigned int  g0245d_p1th_wev[4], g0245d_p1th_cont[4], g0245d_p1th_upc[4];\n"
    assert a.count(old) == 1, "arm anchor"
    add = ("/* g0245d v1130: why does launchd's thread die? */\n"
           "unsigned int  g0245d_isig_n, g0245d_isig_no, g0245d_isig_flavor;\n"
           "unsigned int  g0245d_iexc_n, g0245d_iexc_type, g0245d_iexc_code, g0245d_iexc_sub, g0245d_iexc_upc;\n"
           "unsigned int  g0245d_iexit_n, g0245d_iexit_xstat, g0245d_iexit_rns, g0245d_iexit_rcode;\n")
    a = a.replace(old, old + add, 1); wr(ARM, a); print("arm ok")

k = rd(KS)
if "g0245d_isig_n" not in k:
    old = "\t/* catch unexpected initproc kills early for easier debuggging */\n"
    assert k.count(old) == 1, "sig anchor: %d" % k.count(old)
    add = ("\t{ extern unsigned int g0245d_isig_n, g0245d_isig_no, g0245d_isig_flavor;\n"
           "\t  if (p == initproc) {\n"
           "\t\tg0245d_isig_n++;\n"
           "\t\tg0245d_isig_no = (unsigned int)signum;\n"
           "\t\tg0245d_isig_flavor = (unsigned int)flavor;\n"
           "\t  } }\n")
    k = k.replace(old, add + old, 1); wr(KS, k); print("ks ok")

e = rd(EXC)
if "g0245d_iexc_n" not in e:
    old = "\ttro     = get_thread_ro(thread);\n"
    assert e.count(old) == 1, "exc anchor: %d" % e.count(old)
    add = ("\t{ extern unsigned int g0245d_p1_tasklo, g0245d_iexc_n, g0245d_iexc_type,\n"
           "\t    g0245d_iexc_code, g0245d_iexc_sub, g0245d_iexc_upc;\n"
           "\t  if (g0245d_p1_tasklo != 0 &&\n"
           "\t      (unsigned int)(unsigned long)(void *)tro->tro_task == g0245d_p1_tasklo) {\n"
           "\t\tstruct arm_saved_state *_gss;\n"
           "\t\textern struct arm_saved_state *find_user_regs(thread_t);\n"
           "\t\textern uint64_t ml_get_backtrace_pc(struct arm_saved_state *);\n"
           "\t\tg0245d_iexc_n++;\n"
           "\t\tg0245d_iexc_type = (unsigned int)exception;\n"
           "\t\tg0245d_iexc_code = (codeCnt > 0) ? (unsigned int)(unsigned long long)code[0] : 0xffffffffu;\n"
           "\t\tg0245d_iexc_sub  = (codeCnt > 1) ? (unsigned int)(unsigned long long)code[1] : 0xffffffffu;\n"
           "\t\t_gss = find_user_regs(thread);\n"
           "\t\tg0245d_iexc_upc = (_gss != NULL) ?\n"
           "\t\t    (unsigned int)(ml_get_backtrace_pc(_gss) & 0xffffffffUL) : 0xffffffffu;\n"
           "\t  } }\n")
    e = e.replace(old, old + add, 1); wr(EXC, e); print("exc ok")

x = rd(KX)
if "g0245d_iexit_n" not in x:
    # definition at ~2223: 'void\nproc_exit(proc_t p)\n{'
    old = "void\nproc_exit(proc_t p)\n{\n"
    assert x.count(old) == 1, "exit anchor: %d" % x.count(old)
    add = ("void\nproc_exit(proc_t p)\n{\n"
           "\t{ extern unsigned int g0245d_iexit_n, g0245d_iexit_xstat,\n"
           "\t    g0245d_iexit_rns, g0245d_iexit_rcode;\n"
           "\t  if (p == initproc) {\n"
           "\t\tg0245d_iexit_n++;\n"
           "\t\tg0245d_iexit_xstat = (unsigned int)p->p_xstat;\n"
           "\t\tg0245d_iexit_rns = 0xeeeeeeeeu;\n"
           "\t\tg0245d_iexit_rcode = 0xeeeeeeeeu;\n"
           "\t\tif (p->p_exit_reason != NULL) {\n"
           "\t\t\tg0245d_iexit_rns = (unsigned int)p->p_exit_reason->osr_namespace;\n"
           "\t\t\tg0245d_iexit_rcode = (unsigned int)(p->p_exit_reason->osr_code & 0xffffffffULL);\n"
           "\t\t}\n"
           "\t  } }\n")
    x = x.replace(old, add, 1); wr(KX, x); print("kx ok")

print("PATCH1130 DONE")
