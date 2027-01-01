# -*- coding: utf-8 -*-
# v1111 EXPERIMENT: is the post-L92 freeze caused by the scheduler's first
# switch to PID1's never-run thread (right after thread_bind(PROCESSOR_NULL)
# releases the pin)?  Evidence so far: freeze point slides along newly added
# probes (202->212->228->231) => async event; ktok(126) (bsdinit_task entry)
# never appears; es stalls at 92; whole panel stops repainting.
# v1111: right after the sthr tag (after step 92, before the trace),
#   thread_suspend((thread_t)g0245d_it)   -- never-run thread: thread_wait
#   returns at once (not oncpu), no blocking.
#   Report gains " ex": 1 = suspend returned KERN_SUCCESS, 10+rc otherwise.
# Outcomes:
#   - machine advances past L92 (es 93/95+..., ex=1 on panel) -> PROVEN the
#     first dispatch of PID1 is the killer.  Then v1112 fixes the real bug.
#   - still freezes at sz~(231..) -> switch theory wrong; keep drilling.
ST  = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/kern/startup.c"
ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"

s = open(ST, "r", encoding="utf-8").read()
assert "v1111rc" not in s
old = "\t{ extern void *g0245d_sthr; g0245d_sthr = (void *)current_thread(); }   /* v1107 */\n"
assert s.count(old) == 1
new = old + (
    "\t/* v1111 experiment: suspend PID1's never-run thread so the tick after\n"
    "\t * the unbind cannot switch to it. */\n"
    "\t{ extern void *g0245d_it; extern unsigned int g0245d_exp;\n"
    "\t  extern kern_return_t thread_suspend(thread_t);\n"
    "\t  kern_return_t v1111rc = thread_suspend((thread_t)g0245d_it);\n"
    "\t  g0245d_exp = (v1111rc == KERN_SUCCESS) ? 1u : (10u + (unsigned int)v1111rc); }\n")
open(ST, "w", encoding="utf-8").write(s.replace(old, new, 1))

a = open(ARM, "r", encoding="utf-8").read()
assert "g0245d_exp" not in a
old = "unsigned int g0245d_slast;      /* v1107: last step number pid1 entered */\n"
assert a.count(old) == 1
a = a.replace(old, "unsigned int g0245d_exp;        /* v1111: thread_suspend(pid1) result */\n" + old, 1)

old = ('\t\t{ extern unsigned int g0245d_slast, g0245d_szone;\n'
       '\t\tp = g0245d_pin_s(p, " sl");\n'
       '\t\tp = g0245d_report_u(p, g0245d_slast & 0xffffu);\n'
       '\t\tp = g0245d_pin_s(p, " sz");\n'
       '\t\tp = g0245d_report_u(p, g0245d_szone & 0xffffu); }\n')
assert a.count(old) == 1, "sl/sz block=%d" % a.count(old)
new = old + ('\t\t{ extern unsigned int g0245d_exp;\n'
             '\t\tp = g0245d_pin_s(p, " ex");\n'
             '\t\tp = g0245d_report_u(p, g0245d_exp & 0xffffu); }\n')
a = a.replace(old, new, 1)
open(ARM, "w", encoding="utf-8").write(a)
print("PATCH1111 DONE")
