# -*- coding: utf-8 -*-
# v1116 - pure observation of the 229-window freeze (idempotent).
ST  = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/kern/startup.c"
ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"

s = open(ST, "r", encoding="utf-8").read()
if '"v1116 vfdp ret"' not in s:
    old = ("\t/* v1111 experiment: suspend PID1's never-run thread so the tick after\n"
           "\t * the unbind cannot switch to it. */\n"
           "\t{ extern void *g0245d_it; extern unsigned int g0245d_exp;\n"
           "\t  extern kern_return_t thread_suspend(thread_t);\n"
           "\t  kern_return_t v1111rc = thread_suspend((thread_t)g0245d_it);\n"
           "\t  g0245d_exp = (v1111rc == KERN_SUCCESS) ? 1u : (10u + (unsigned int)v1111rc); }\n"
           "\t/* v1115: keep this thread un-preemptible through the post-unbind\n"
           "\t * window; if the freeze slides away, the killer was the first\n"
           "\t * context switch. */\n"
           "\t{ extern void _disable_preemption(void); extern unsigned int g0245d_exp;\n"
           "\t  _disable_preemption();\n"
           "\t  g0245d_exp = 2u; }\n")
    assert s.count(old) == 1, "v1111+v1115 chunk=%d" % s.count(old)
    new = ("\t/* v1116: both v1111/v1115 interventions removed. */\n")
    s = s.replace(old, new, 1)
    for a, b in (('"v1115 vfdp ret"', '"v1116 vfdp ret"'),
                 ('"v1115 pgo ent"', '"v1116 pgo ent"')):
        assert s.count(a) == 1, a
        s = s.replace(a, b, 1)
    open(ST, "w", encoding="utf-8").write(s)
print("startup.c ok")

a = open(ARM, "r", encoding="utf-8").read()
if "g0245d_cur_thr" not in a:
    old = "unsigned int  g0245d_no_preempt = 1;\n"
    assert a.count(old) == 1
    new = old + (
        "/* g0245d v1116: who is the CPU actually executing at each tick. */\n"
        "unsigned int    g0245d_cur_thr;    /* v1116: tpidr_el1 low 32 at each tick */\n"
        "unsigned int    g0245d_cur_st_n;   /* v1116: ticks that found the startup thread */\n"
        "unsigned int    g0245d_cur_ot_n;   /* v1116: ticks that found someone else */\n")
    a = a.replace(old, new, 1)

    old = ("g0245d_tick(unsigned long long abstime, unsigned long long pc,\n"
           "    unsigned int user, unsigned long long ifp, unsigned long long isp)\n"
           "{\n"
           "\t{ extern void *g0245d_it; extern unsigned int g0245d_tk_n;\n")
    assert a.count(old) == 1, "tick head=%d" % a.count(old)
    new = ("g0245d_tick(unsigned long long abstime, unsigned long long pc,\n"
           "    unsigned int user, unsigned long long ifp, unsigned long long isp)\n"
           "{\n"
           "\t{ /* v1116: sample who is executing at each tick */\n"
           "\t  extern void *g0245d_sthr;\n"
           "\t  extern unsigned int g0245d_cur_thr, g0245d_cur_st_n, g0245d_cur_ot_n;\n"
           "\t  unsigned long long g0245d_tp2;\n"
           "\t  __asm__ volatile(\"mrs %0, tpidr_el1\" : \"=r\" (g0245d_tp2));\n"
           "\t  g0245d_cur_thr = (unsigned int)(g0245d_tp2 & 0xffffffffULL);\n"
           "\t  if (g0245d_sthr != 0) {\n"
           "\t\tif ((void *)g0245d_tp2 == (void *)g0245d_sthr) {\n"
           "\t\t\tg0245d_cur_st_n++;\n"
           "\t\t} else {\n"
           "\t\t\tg0245d_cur_ot_n++;\n"
           "\t\t}\n"
           "\t  } }\n"
           "\t{ extern void *g0245d_it; extern unsigned int g0245d_tk_n;\n")
    a = a.replace(old, new, 1)
open(ARM, "w", encoding="utf-8").write(a)

a = open(ARM, "r", encoding="utf-8").read()
if '" th="' not in a:
    old = ('\tg0245d_con_puts(" raw=");\n'
           '\tg0245d_con_putu(g0245d_tick_raw, 10, 0);\n'
           '\tg0245d_con_puts(" sk=");\n'
           '\tg0245d_con_putu(g0245d_tick_skip, 10, 0);\n'
           '\tg0245d_con_puts(" kf=");\n'
           '\tg0245d_con_putu(g0245d_kflt_n, 10, 0);\n'
           '\tg0245d_con_puts(" h=");\n'
           '\tg0245d_con_putu(g0245d_tick_heal, 10, 0);\n'
           '\tg0245d_con_puts(" pc=");\n'
           '\tg0245d_con_putu((unsigned long)(pc & 0xffffffffULL), 16, 0);\n'
           '\tg0245d_con_puts(" u=");\n'
           '\tg0245d_con_putu((unsigned long)(user & 1u), 10, 0);\n'
           '\tg0245d_con_puts(" sy=");\n'
           '\tg0245d_con_putu(g0245d_svc_last_no, 10, 0);\n'
           '\tg0245d_con_puts(" pg=");\n'
           '\tg0245d_con_putu((unsigned long)g0245d_pg_in, 10, 0);\n'
           '\tg0245d_con_putc(\'/\');\n'
           '\tg0245d_con_putu((unsigned long)g0245d_pg_out, 10, 0);\n'
           '\tg0245d_con_puts(" wg=");\n'
           '\tg0245d_con_putu(g0245d_wg_att, 10, 0);\n'
           '\tg0245d_con_putc(\'/\');\n'
           '\tg0245d_con_putu(g0245d_wg_ok, 10, 0);\n'
           '\tg0245d_con_putc(\'/\');\n'
           '\tg0245d_con_putu(g0245d_wg_fail, 10, 0);\n'
           '\tg0245d_con_putc(\'/\');\n'
           '\tg0245d_con_putu(g0245d_wg_last_kr, 10, 0);\n')
    tail = ('\tg0245d_con_puts(" e=");\n'
            '\t{ extern unsigned int g0245d_exec_stage;\n'
            '\t  g0245d_con_putu((unsigned long)g0245d_exec_stage, 10, 0); }\n'
            '\tg0245d_con_puts(" pc=");\n'
            '\tg0245d_con_putu((unsigned long)(pc & 0xffffffffULL), 16, 0);\n'
            '\t{ extern unsigned int g0245d_cur_thr, g0245d_cur_st_n, g0245d_cur_ot_n;\n'
            '\t  extern unsigned int g0245d_blk_n, g0245d_ts_n, g0245d_ast_n, g0245d_td_n;\n'
            '\t  g0245d_con_puts(" th=");\n'
            '\t  g0245d_con_putu((unsigned long)g0245d_cur_thr, 16, 8);\n'
            '\t  g0245d_con_puts(" c=");\n'
            '\t  g0245d_con_putu((unsigned long)g0245d_cur_st_n, 10, 0);\n'
            '\t  g0245d_con_putc(\'/\');\n'
            '\t  g0245d_con_putu((unsigned long)g0245d_cur_ot_n, 10, 0);\n'
            '\t  g0245d_con_puts(" b=");\n'
            '\t  g0245d_con_putu((unsigned long)g0245d_blk_n, 10, 0);\n'
            '\t  g0245d_con_puts(" t=");\n'
            '\t  g0245d_con_putu((unsigned long)g0245d_ts_n, 10, 0);\n'
            '\t  g0245d_con_puts(" a=");\n'
            '\t  g0245d_con_putu((unsigned long)g0245d_ast_n, 10, 0);\n'
            '\t  g0245d_con_puts(" d=");\n'
            '\t  g0245d_con_putu((unsigned long)g0245d_td_n, 10, 0); }\n')
    old_n = a.count(old)
    assert old_n == 1, "tick tail=%d" % old_n
    a = a.replace(old, tail, 1)
    open(ARM, "w", encoding="utf-8").write(a)
print("PATCH1116 DONE")