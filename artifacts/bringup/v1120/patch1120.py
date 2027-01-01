# -*- coding: utf-8 -*-
# v1120 - v1119 facts: PID1 (sched_pri 31) sits in the clutch root (ins_kind=1)
# but a pri-95 thread (BASEPRI_PREEMPT_HIGH band: daemon.thread-stack /
# thread_call workers) is chosen on every single sched_clutch_choose_thread,
# so init is starved forever (pick_it=0, btr_n=0).
#   * identify the 95-thread: record chosen thread addr + continuation +
#     "is it current" at every choose; count daemon.thread-stack invokes and
#     thread_call_thread entries.
#   * experiment: raise the PID1 thread to sched_pri 102 right before
#     task_clear_return_wait so it outranks the band-95 spinner; if the boot
#     then advances past task_wait_to_return the starvation model is proven.
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = T + "/osfmk/arm/arm_init.c"
CL = T + "/osfmk/kern/sched_clutch.c"
TC = T + "/osfmk/kern/thread.c"
TCALL = T + "/osfmk/kern/thread_call.c"
BInit = T + "/bsd/kern/bsd_init.c"

a = open(ARM, "r", encoding="utf-8").read()
c = open(CL, "r", encoding="utf-8").read()
t = open(TC, "r", encoding="utf-8").read()
k = open(TCALL, "r", encoding="utf-8").read()
b = open(BInit, "r", encoding="utf-8").read()

if "v1120" in a:
    print("ALREADY PATCHED")
    raise SystemExit(0)

# ---- 1) arm_init.c: new globals after the v1119 block ----
old = "unsigned int  g0245d_it_rq;       /* PID1 thread->runq (low32) at panic */\n"
assert a.count(old) == 1, "it_rq anchor=%d" % a.count(old)
new = old + (
    "/* g0245d v1120: identify the pri-95 thread that owns the root */\n"
    "unsigned int  g0245d_pick_addr;    /* last thread returned by choose_thread */\n"
    "unsigned int  g0245d_pick_cont;    /* its continuation (low32) */\n"
    "unsigned int  g0245d_pick_self;    /* 1 when chosen == current_thread() */\n"
    "unsigned int  g0245d_tsi_n;        /* thread_stack_queue_invoke() entries */\n"
    "unsigned int  g0245d_tct_n;        /* thread_call_thread() entries */\n"
    "unsigned int  g0245d_bump_pri;     /* v1120: priority written into PID1 */\n")
a = a.replace(old, new, 1)

# ---- 2) arm_init.c: bump helper next to g0245d_it ----
old = "void         *g0245d_it;       /* PID1's thread, captured in bsd_utaskbootstrap */\n"
assert a.count(old) == 1, "it anchor=%d" % a.count(old)
new = old + (
    "\n"
    "/* g0245d v1120: lift the init thread above the BASEPRI_PREEMPT_HIGH\n"
    " * band so the pri-95 spinner cannot starve it.  Called from\n"
    " * bsd_utaskbootstrap() just before task_clear_return_wait(). */\n"
    "void\n"
    "g0245d_bump_pid1(void *arg)\n"
    "{\n"
    "\tthread_t th = (thread_t)arg;\n"
    "\t{ extern unsigned int g0245d_bump_pri; g0245d_bump_pri = 102u; }\n"
    "\tth->sched_pri = 102;\n"
    "\tth->base_pri = 102;\n"
    "}\n")
a = a.replace(old, new, 1)
open(ARM, "w", encoding="utf-8").write(a)

# ---- 3) sched_clutch.c: record who choose_thread returns ----
old = "\t  g0245d_bq_hq = (unsigned int)bound_runq->highq; }\n"
assert c.count(old) == 1, "bq_hq anchor=%d" % c.count(old)
new = ("\t  g0245d_bq_hq = (unsigned int)bound_runq->highq;\n"
       "\t  if (thread != THREAD_NULL) {\n"
       "\t\textern unsigned int g0245d_pick_addr, g0245d_pick_cont, g0245d_pick_self;\n"
       "\t\tg0245d_pick_addr = (unsigned int)((unsigned long)thread & 0xffffffffUL);\n"
       "\t\tg0245d_pick_cont = (unsigned int)((unsigned long)thread->continuation & 0xffffffffUL);\n"
       "\t\tg0245d_pick_self = (thread == current_thread()) ? 1u : 0u;\n"
       "\t  } }\n")
c = c.replace(old, new, 1)
open(CL, "w", encoding="utf-8").write(c)

# ---- 4) thread.c: count daemon.thread-stack invokes ----
old = "\tassert(dq == &thread_stack_queue);\n"
assert t.count(old) == 1, "tsq anchor=%d" % t.count(old)
new = ("\t{ extern unsigned int g0245d_tsi_n; g0245d_tsi_n++; }\n"
       "\tassert(dq == &thread_stack_queue);\n")
t = t.replace(old, new, 1)
open(TC, "w", encoding="utf-8").write(t)

# ---- 5) thread_call.c: count thread_call_thread entries ----
old = ("static void\n"
       "thread_call_thread(\n"
       "\tthread_call_group_t             group,\n"
       "\twait_result_t                   wres)\n"
       "{\n"
       "\tthread_t self = current_thread();\n")
assert k.count(old) == 1, "tct anchor=%d" % k.count(old)
new = old.replace("\tthread_t self = current_thread();\n",
                  "\t{ extern unsigned int g0245d_tct_n; g0245d_tct_n++; }\n"
                  "\tthread_t self = current_thread();\n")
k = k.replace(old, new, 1)
open(TCALL, "w", encoding="utf-8").write(k)

# ---- 6) bsd_init.c: call the bump before the release ----
old = ("\t{ extern void g0245d_step(unsigned int, const char *);\n"
       "\t  g0245d_step(67, \"L67 ubts crw\"); }\n")
assert b.count(old) == 1, "step67 anchor=%d" % b.count(old)
new = ("\t{ extern void g0245d_bump_pid1(void *);\n"
       "\t  g0245d_bump_pid1((void *)thread); }\n"
       "\t{ extern void g0245d_step(unsigned int, const char *);\n"
       "\t  g0245d_step(67, \"L67 ubts crw\"); }\n")
b = b.replace(old, new, 1)
open(BInit, "w", encoding="utf-8").write(b)

print("PATCH1120 DONE")
