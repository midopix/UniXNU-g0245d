# -*- coding: utf-8 -*-
# v1117 - the stack-allocation livelock: observe + per-thread stack reserve.
#
# v1116 showed (video + irqrow + symbols):
#   * machine alive, PID1 (th==it, e=126=bsdinit_task entry ktok) spins in
#     thread_block_reason's do{select while(!invoke)} loop;
#   * last irq-mask caller RA = _thread_select+0x4b0, first post-0x57 pin at
#     _thread_block_reason+0x88, another sample in _sched_clutch_bucket_runq_remove;
#   * thread_invoke has exactly ONE return-FALSE path: stack_alloc_try() fails.
# Mechanism: a runnable thread without a kernel stack (the mpsc
# "daemon.thread-stack" itself, or any woken continuation thread) can never
# get one because the free list is empty and the only extender of the pool
# needs a stack to run.  Each loop iteration toggles DAIF, which is why the
# tick always samples ml_set_interrupts_enabled_with_debug+0x50 and the tick
# rate collapsed.
# v1117 changes:
#   1. probes: count invoke-failures + record the starved thread + its state
#      (g0245d_invf_n/thr/st, arm_init globals);
#   2. tick row drops th/c/t/a/d, shows: xf=<starved thread> b=<blocks>
#      iF=<invoke fails> s=<stack_total>:<stack_free_count>;
#   3. fix attempt (upstream-semantics extension): stack_alloc() also hands
#      the thread a reserved_stack so stack_alloc_try() can always satisfy
#      its final fallback (stack.c already prefers cache -> free_list ->
#      reserved_stack);
#   4. stack_free_count de-static'ed so the tick row can read it.
SP  = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/kern/sched_prim.c"
STK = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/kern/stack.c"
ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"

# ---- 1. sched_prim.c: probe at the only FALSE path -------------------------
s = open(SP, "r", encoding="utf-8").read()
old = ("\t\t\tif (!stack_alloc_try(thread)) {\n"
       "\t\t\t\tthread_unlock(thread);\n"
       "\t\t\t\tthread_stack_enqueue(thread);\n"
       "\t\t\t\treturn FALSE;\n"
       "\t\t\t}\n")
assert s.count(old) == 1, "invf anchor=%d" % s.count(old)
new = ("\t\t\tif (!stack_alloc_try(thread)) {\n"
       "\t\t\t\t{ /* g0245d v1117: the stack-allocation livelock probe */\n"
       "\t\t\t\t  extern unsigned int g0245d_invf_n, g0245d_invf_thr, g0245d_invf_st;\n"
       "\t\t\t\t  g0245d_invf_n++;\n"
       "\t\t\t\t  g0245d_invf_thr =\n"
       "\t\t\t\t      (unsigned int)((unsigned long)thread & 0xffffffffUL);\n"
       "\t\t\t\t  g0245d_invf_st = (unsigned int)(thread->state & 0xffffu); }\n"
       "\t\t\t\tthread_unlock(thread);\n"
       "\t\t\t\tthread_stack_enqueue(thread);\n"
       "\t\t\t\treturn FALSE;\n"
       "\t\t\t}\n")
s = s.replace(old, new, 1)
open(SP, "w", encoding="utf-8").write(s)
print("sched_prim ok")

# ---- 2. stack.c: reserve + de-static ---------------------------------------
a = open(STK, "r", encoding="utf-8").read()
old = "static unsigned int             stack_free_count, stack_free_hiwat;             /* free list count */\n"
assert a.count(old) == 1, "stack_static anchor=%d" % a.count(old)
new = ("unsigned int                    stack_free_count;   /* v1117: non-static, read by tick row */\n"
       "static unsigned int             stack_free_hiwat;             /* free list count */\n")
a = a.replace(old, new, 1)

old = ("void\n"
       "stack_alloc(\n"
       "\tthread_t        thread)\n"
       "{\n"
       "\tassert(thread->kernel_stack == 0);\n"
       "\tmachine_stack_attach(thread, stack_alloc_internal());\n"
       "}\n")
assert a.count(old) == 1, "stack_alloc anchor=%d" % a.count(old)
new = ("void\n"
       "stack_alloc(\n"
       "\tthread_t        thread)\n"
       "{\n"
       "\tassert(thread->kernel_stack == 0);\n"
       "\tmachine_stack_attach(thread, stack_alloc_internal());\n"
       "\t{ /* g0245d v1117: keep one reserved stack per thread so that\n"
       "\t   * stack_alloc_try()'s final fallback can always satisfy an\n"
       "\t   * invoke; without it a starved runnable thread livelocks the\n"
       "\t   * scheduler when the free list runs dry. */\n"
       "\t  if (thread->reserved_stack == 0) {\n"
       "\t\tthread->reserved_stack = stack_alloc_internal();\n"
       "\t  } }\n"
       "}\n")
a = a.replace(old, new, 1)
open(STK, "w", encoding="utf-8").write(a)
print("stack.c ok")

# ---- 3. arm_init.c: globals + tick row -------------------------------------
a = open(ARM, "r", encoding="utf-8").read()
old = "unsigned int    g0245d_cur_ot_n;   /* v1116: ticks that found someone else */\n"
assert a.count(old) == 1, "arm globals anchor=%d" % a.count(old)
new = old + (
    "/* g0245d v1117: the stack-allocation livelock. */\n"
    "unsigned int    g0245d_invf_n;     /* v1117: thread_invoke stack-alloc failures */\n"
    "unsigned int    g0245d_invf_thr;   /* v1117: the starved thread, low 32 */\n"
    "unsigned int    g0245d_invf_st;    /* v1117: that thread's state */\n")
a = a.replace(old, new, 1)

old = ('\t{ extern unsigned int g0245d_cur_thr, g0245d_cur_st_n, g0245d_cur_ot_n;\n'
       '\t  extern unsigned int g0245d_blk_n, g0245d_ts_n, g0245d_ast_n, g0245d_td_n;\n'
       '\t  g0245d_con_puts(" th=");\n'
       '\t  g0245d_con_putu((unsigned long)g0245d_cur_thr, 16, 8);\n'
       '\t  g0245d_con_puts(" c=");\n'
       '\t  g0245d_con_putu((unsigned long)g0245d_cur_st_n, 10, 0);\n'
       "\t  g0245d_con_putc('/');\n"
       '\t  g0245d_con_putu((unsigned long)g0245d_cur_ot_n, 10, 0);\n'
       '\t  g0245d_con_puts(" b=");\n'
       '\t  g0245d_con_putu((unsigned long)g0245d_blk_n, 10, 0);\n'
       '\t  g0245d_con_puts(" t=");\n'
       '\t  g0245d_con_putu((unsigned long)g0245d_ts_n, 10, 0);\n'
       '\t  g0245d_con_puts(" a=");\n'
       '\t  g0245d_con_putu((unsigned long)g0245d_ast_n, 10, 0);\n'
       '\t  g0245d_con_puts(" d=");\n'
       '\t  g0245d_con_putu((unsigned long)g0245d_td_n, 10, 0); }\n')
assert a.count(old) == 1, "tick tail v1116 anchor=%d" % a.count(old)
new = ('\t{ extern unsigned int g0245d_invf_n, g0245d_invf_thr;\n'
       '\t  extern unsigned int g0245d_blk_n;\n'
       '\t  extern unsigned int stack_total, stack_free_count;\n'
       '\t  g0245d_con_puts(" xf=");\n'
       '\t  g0245d_con_putu((unsigned long)g0245d_invf_thr, 16, 8);\n'
       '\t  g0245d_con_puts(" b=");\n'
       '\t  g0245d_con_putu((unsigned long)g0245d_blk_n, 10, 0);\n'
       '\t  g0245d_con_puts(" iF=");\n'
       '\t  g0245d_con_putu((unsigned long)g0245d_invf_n, 10, 0);\n'
       '\t  g0245d_con_puts(" s=");\n'
       '\t  g0245d_con_putu((unsigned long)stack_total, 10, 0);\n'
       "\t  g0245d_con_putc(':');\n"
       '\t  g0245d_con_putu((unsigned long)stack_free_count, 10, 0); }\n')
a = a.replace(old, new, 1)
open(ARM, "w", encoding="utf-8").write(a)
print("PATCH1117 DONE")
