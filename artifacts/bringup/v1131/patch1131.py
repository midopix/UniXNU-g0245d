# -*- coding: utf-8 -*-
# v1131: v1129/v1130's thread-walk crashed the kernel at the tick-4000 dump:
# the PID1 task pointer was truncated to 32 bits and reconstructed without
# the 0xfffffff0 high half, so _gpt->threads deref faulted (dump lost the
# deliberate panic marker; sig/exc/exit probes are trustworthy though: no
# signal, no exception, no exit for PID1).
# Fix: store the FULL 64-bit task pointer (g0245d_p1_task64) and reconstruct
# exactly; sanity-check the high half before deref.
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = T + "/osfmk/arm/arm_init.c"
EX  = T + "/bsd/kern/kern_exec.c"
def rd(p): return open(p, "r", encoding="utf-8").read()
def wr(p, s): open(p, "w", encoding="utf-8").write(s)

a = rd(ARM)
if "g0245d_p1_task64" not in a:
    old = "unsigned int  g0245d_p1th_wev[4], g0245d_p1th_cont[4], g0245d_p1th_upc[4];\n"
    assert a.count(old) == 1, "arm globals anchor"
    a = a.replace(old, old + "unsigned long long g0245d_p1_task64;\n", 1)
    old = "\t\t{ extern unsigned int g0245d_p1_tasklo, g0245d_p1tc, g0245d_p1th_n;\n"
    assert a.count(old) == 1, "walk decl anchor"
    new = ("\t\t{ extern unsigned int g0245d_p1_tasklo, g0245d_p1tc, g0245d_p1th_n;\n"
           "\t\t  extern unsigned long long g0245d_p1_task64;\n")
    a = a.replace(old, new, 1)
    old = "\t\t  task_t _gpt = (task_t)(unsigned long)g0245d_p1_tasklo;\n"
    assert a.count(old) == 1, "walk ptr anchor"
    new = ("\t\t  task_t _gpt = (task_t)(unsigned long)g0245d_p1_task64;\n"
           "\t\t  if (((unsigned long long)(unsigned long)_gpt >> 40ULL) != 0xffffffULL) {\n"
           "\t\t\t_gpt = NULL; /* g0245d v1131: truncated/garbage pointer guard */\n"
           "\t\t  }\n")
    a = a.replace(old, new, 1)
    wr(ARM, a); print("arm ok")

e = rd(EX)
old = ("\t\t{ extern unsigned int g0245d_p1_tasklo;\n"
       "\t\t  g0245d_p1_tasklo = (unsigned int)(unsigned long)(void *)current_task(); }\n")
assert e.count(old) == 1, "exec task anchor: %d" % e.count(old)
new = ("\t\t{ extern unsigned int g0245d_p1_tasklo;\n"
       "\t\t  extern unsigned long long g0245d_p1_task64;\n"
       "\t\t  g0245d_p1_tasklo = (unsigned int)(unsigned long)(void *)current_task();\n"
       "\t\t  g0245d_p1_task64 = (unsigned long long)(unsigned long)(void *)current_task(); }\n")
e = e.replace(old, new, 1); wr(EX, e); print("exec ok")

print("PATCH1131 DONE")
