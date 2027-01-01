# -*- coding: utf-8 -*-
# v1119 - build on v1118's data:
#   * PID1 was enqueued into the clutch scheduler exactly once (en_it=1),
#     the root is examined on every choose (cl_root_ok=1) yet it was never
#     picked (btr_n=0, it_off_n=0, pid1_phase=0).
#   * add probes: enqueue branch (clutch-insert vs bound-runq), PID1 sched_pri/
#     sched_flags at enqueue, whether choose_thread ever returns PID1, the
#     sched_pri of the thread actually chosen, bound runq count/highq, and
#     a PID1 thread-state snapshot right before the deliberate panic.
#   * move the deliberate panic from tick 2500 to tick 400 (~8 min -> faster).
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = T + "/osfmk/arm/arm_init.c"
CL = T + "/osfmk/kern/sched_clutch.c"

a = open(ARM, "r", encoding="utf-8").read()
c = open(CL, "r", encoding="utf-8").read()

if "v1119" in a:
    print("ALREADY PATCHED")
    raise SystemExit(0)

# ---- 1) new globals in arm_init.c ----
old = "void         *g0245d_en_root;    /* root PID1 was inserted into */\n"
assert a.count(old) == 1, "en_root anchor=%d" % a.count(old)
new = old + (
    "/* g0245d v1119: why is the once-enqueued PID1 never chosen? */\n"
    "unsigned int  g0245d_ins_kind;    /* PID1 enqueue branch: 1=clutch insert, 2=bound runq */\n"
    "unsigned int  g0245d_ins_pri;     /* PID1 sched_pri at its only enqueue */\n"
    "unsigned int  g0245d_ins_flags;   /* PID1 sched_flags at that enqueue */\n"
    "unsigned int  g0245d_pick_it;     /* sched_clutch_choose_thread() returned PID1 */\n"
    "unsigned int  g0245d_pick_pri;    /* sched_pri of the thread chosen last */\n"
    "unsigned int  g0245d_bq_cnt;      /* bound_runq->count at last choose */\n"
    "unsigned int  g0245d_bq_hq;       /* bound_runq->highq at last choose */\n"
    "unsigned int  g0245d_it_state;    /* PID1 thread->state at panic */\n"
    "unsigned int  g0245d_it_pri;      /* PID1 thread->sched_pri at panic */\n"
    "unsigned int  g0245d_it_basepri;  /* PID1 thread->base_pri at panic */\n"
    "unsigned int  g0245d_it_sflags;   /* PID1 thread->sched_flags at panic */\n"
    "unsigned int  g0245d_it_rq;       /* PID1 thread->runq (low32) at panic */\n"
)
a = a.replace(old, new, 1)

# ---- 2) tick panic: earlier + snapshot ----
old = ("\t  if (g0245d_tick_n == 2500u) {\n"
       "\t\tpanic(\"g0245d v1118 deliberate dump\");\n"
       "\t  } }\n")
assert a.count(old) == 1, "panic anchor=%d" % a.count(old)
new = ("\t  if (g0245d_tick_n == 400u) {\n"
       "\t\t{ /* v1119: snapshot PID1's thread state right before the dump */\n"
       "\t\t  extern void *g0245d_it;\n"
       "\t\t  extern unsigned int g0245d_it_state, g0245d_it_pri, g0245d_it_sflags,\n"
       "\t\t      g0245d_it_basepri, g0245d_it_rq;\n"
       "\t\t  if (g0245d_it != NULL) {\n"
       "\t\t\tthread_t g0245d_t = (thread_t)g0245d_it;\n"
       "\t\t\tg0245d_it_state = (unsigned int)g0245d_t->state;\n"
       "\t\t\tg0245d_it_pri = (unsigned int)(unsigned short)g0245d_t->sched_pri;\n"
       "\t\t\tg0245d_it_basepri = (unsigned int)(unsigned short)g0245d_t->base_pri;\n"
       "\t\t\tg0245d_it_sflags = g0245d_t->sched_flags;\n"
       "\t\t\tg0245d_it_rq = (unsigned int)((unsigned long)g0245d_t->runq & 0xffffffffUL);\n"
       "\t\t  } }\n"
       "\t\tpanic(\"g0245d v1119 deliberate dump\");\n"
       "\t  } }\n")
a = a.replace(old, new, 1)

open(ARM, "w", encoding="utf-8").write(a)

# ---- 3) sched_clutch.c: enqueue branch probe ----
old = "\t\tg0245d_en_cnt = sched_clutch_root_count(g0245d_er);\n"
assert c.count(old) == 1, "en_cnt anchor=%d" % c.count(old)
new = old + (
    "\t\t{ extern unsigned int g0245d_ins_kind, g0245d_ins_pri, g0245d_ins_flags;\n"
    "\t\t  g0245d_ins_kind = SCHED_CLUTCH_THREAD_ELIGIBLE(thread) ? 1u : 2u;\n"
    "\t\t  g0245d_ins_pri = (unsigned int)(unsigned short)thread->sched_pri;\n"
    "\t\t  g0245d_ins_flags = thread->sched_flags; }\n")
c = c.replace(old, new, 1)

# ---- 4) sched_clutch.c: choose_thread result probe ----
old = ("\t{ extern void g0245d_live(unsigned int, const char *);\n"
       "\t  g0245d_live(0x7e, \"got\"); }\n"
       "\treturn thread;\n")
assert c.count(old) == 1, "choose tail anchor=%d" % c.count(old)
new = ("\t{ extern void g0245d_live(unsigned int, const char *);\n"
       "\t  g0245d_live(0x7e, \"got\"); }\n"
       "\t{ extern void *g0245d_it;\n"
       "\t  extern unsigned int g0245d_pick_it, g0245d_pick_pri, g0245d_bq_cnt, g0245d_bq_hq;\n"
       "\t  if (thread != THREAD_NULL && (void *)thread == g0245d_it) { g0245d_pick_it++; }\n"
       "\t  g0245d_pick_pri = (thread != THREAD_NULL) ? (unsigned int)(unsigned short)thread->sched_pri : 0xffffu;\n"
       "\t  g0245d_bq_cnt = (unsigned int)bound_runq->count;\n"
       "\t  g0245d_bq_hq = (unsigned int)bound_runq->highq; }\n"
       "\treturn thread;\n")
c = c.replace(old, new, 1)

open(CL, "w", encoding="utf-8").write(c)
print("PATCH1119 DONE")
