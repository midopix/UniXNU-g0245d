# -*- coding: utf-8 -*-
# v1129: v1128 showed counters frozen between tick 400 and tick 4000: after
# exec (sk_has=0, all signatures passed) the system goes completely quiescent
# - launchd is blocked somewhere.  Add: stash PID1's task pointer at
# process_signature time (kern_exec.c); at the deliberate dump (tick 4000)
# walk task->threads (up to 4) and snapshot each thread's
# state/sched_pri/wait_result/wait_event/continuation and USER pc
# (find_user_regs + ml_get_backtrace_pc).
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = T + "/osfmk/arm/arm_init.c"
EX  = T + "/bsd/kern/kern_exec.c"
def rd(p): return open(p, "r", encoding="utf-8").read()
def wr(p, s): open(p, "w", encoding="utf-8").write(s)

a = rd(ARM)
if "g0245d_p1_tasklo" not in a:
    old = "unsigned int  g0245d_pl_name[9];\n"
    assert a.count(old) == 1, "arm globals anchor"
    add = ("/* g0245d v1129: PID1 thread snapshot at dump */\n"
           "unsigned int  g0245d_p1_tasklo, g0245d_p1tc, g0245d_p1th_n;\n"
           "unsigned int  g0245d_p1th_state[4], g0245d_p1th_pri[4], g0245d_p1th_wres[4];\n"
           "unsigned int  g0245d_p1th_wev[4], g0245d_p1th_cont[4], g0245d_p1th_upc[4];\n")
    a = a.replace(old, old + add, 1)
    old = '\t\tpanic("g0245d v1119 deliberate dump");\n'
    assert a.count(old) == 1, "delib panic anchor: %d" % a.count(old)
    add = ("\t\t{ extern unsigned int g0245d_p1_tasklo, g0245d_p1tc, g0245d_p1th_n;\n"
           "\t\t  extern unsigned int g0245d_p1th_state[4], g0245d_p1th_pri[4],\n"
           "\t\t      g0245d_p1th_wres[4], g0245d_p1th_wev[4], g0245d_p1th_cont[4],\n"
           "\t\t      g0245d_p1th_upc[4];\n"
           "\t\t  task_t _gpt = (task_t)(unsigned long)g0245d_p1_tasklo;\n"
           "\t\t  unsigned int _gi = 0;\n"
           "\t\t  g0245d_p1tc = 0;\n"
           "\t\t  if (_gpt != NULL) {\n"
           "\t\t\tqueue_entry_t _qe = queue_first(&_gpt->threads);\n"
           "\t\t\tg0245d_p1tc = (unsigned int)_gpt->thread_count;\n"
           "\t\t\twhile (_gi < 4 && _qe != (queue_entry_t)&_gpt->threads) {\n"
           "\t\t\t  thread_t _gt = (thread_t)((char *)_qe -\n"
           "\t\t\t      __builtin_offsetof(struct thread, task_threads));\n"
           "\t\t\t  struct arm_saved_state *_gss;\n"
           "\t\t\t  g0245d_p1th_state[_gi] = (unsigned int)_gt->state;\n"
           "\t\t\t  g0245d_p1th_pri[_gi] = (unsigned int)(unsigned short)_gt->sched_pri;\n"
           "\t\t\t  g0245d_p1th_wres[_gi] = (unsigned int)_gt->wait_result;\n"
           "\t\t\t  g0245d_p1th_wev[_gi] = (unsigned int)((unsigned long long)_gt->wait_event & 0xffffffffUL);\n"
           "\t\t\t  g0245d_p1th_cont[_gi] = (unsigned int)((unsigned long)(void *)_gt->continuation & 0xffffffffUL);\n"
           "\t\t\t  _gss = find_user_regs(_gt);\n"
           "\t\t\t  g0245d_p1th_upc[_gi] = (_gss != NULL) ?\n"
           "\t\t\t      (unsigned int)(ml_get_backtrace_pc(_gss) & 0xffffffffUL) : 0xffffffffu;\n"
           "\t\t\t  _gi++;\n"
           "\t\t\t  _qe = queue_next(_qe);\n"
           "\t\t\t}\n"
           "\t\t  }\n"
           "\t\t  g0245d_p1th_n = _gi; }\n")
    a = a.replace(old, add + old, 1)
    wr(ARM, a); print("arm ok")

e = rd(EX)
if "g0245d_p1_tasklo" not in e:
    old = ("\t\t  g0245d_ps_pss_c = (signature_failure_reason != OS_REASON_NULL) ?\n"
           "\t\t      (unsigned int)((unsigned long)(void *)signature_failure_reason & 0xffffffffUL) : 0xffffffffu; }\n")
    assert e.count(old) == 1, "ps_pss anchor: %d" % e.count(old)
    add = ("\t\t{ extern unsigned int g0245d_p1_tasklo;\n"
           "\t\t  g0245d_p1_tasklo = (unsigned int)(unsigned long)(void *)current_thread()->task; }\n")
    e = e.replace(old, old + add, 1); wr(EX, e); print("exec ok")

print("PATCH1129 DONE")
