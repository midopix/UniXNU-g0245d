# -*- coding: utf-8 -*-
# v1115: v1114 proved the machine SURVIVES the freeze (pin grid keeps painting
# each tick; text/hb/report rows identical) - only the startup thread never
# runs again.  All slide-with-layout freeze points are consistent with the
# thread being preempted at the first tick after thread_bind(PROCESSOR_NULL)
# and then never dispatched again (v1111 suspending PID1 changes nothing: the
# preemption switch target is the idle thread).  A/B test:
#   - disable preemption right after L92 (before the trace),
#   - add visibility traces: "v1115 vfdp ret" after vm_free_delayed_pages()
#     and kl probes unchanged; exp: 2=preempt off, 3=vfdp returned, 4=about
#     to enter vm_pageout.
# Outcomes: kl=112/es=95..94 on the panel => context-switch-loss confirmed
# and the boot advances to vm_pageout.  Identical sz236 freeze => theory dead.
ST  = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/kern/startup.c"
s = open(ST, "r", encoding="utf-8").read()
assert "v1115" not in s

old = ("\t  kern_return_t v1111rc = thread_suspend((thread_t)g0245d_it);\n"
       "\t  g0245d_exp = (v1111rc == KERN_SUCCESS) ? 1u : (10u + (unsigned int)v1111rc); }\n")
assert s.count(old) == 1, "v1111 block=%d" % s.count(old)
new = old + (
    "\t/* v1115: keep this thread un-preemptible through the post-unbind\n"
    "\t * window; if the freeze slides away, the killer was the first\n"
    "\t * context switch. */\n"
    "\t{ extern void _disable_preemption(void); extern unsigned int g0245d_exp;\n"
    "\t  _disable_preemption();\n"
    "\t  g0245d_exp = 2u; }\n")
s = s.replace(old, new, 1)

old = "\tvm_free_delayed_pages();\n"
assert s.count(old) == 1, "vfdp=%d" % s.count(old)
new = ("\tvm_free_delayed_pages();\n"
       "\t{ extern void g0245d_trace(const char *); g0245d_trace(\"v1115 vfdp ret\"); }\n"
       "\t{ extern unsigned int g0245d_exp; g0245d_exp = 3u; }\n")
s = s.replace(old, new, 1)

old = "\tvm_pageout();\n\t/*NOTREACHED*/\n}\n"
assert s.count(old) == 1, "pgo=%d" % s.count(old)
new = ("\t{ extern void g0245d_trace(const char *); g0245d_trace(\"v1115 pgo ent\"); }\n"
       "\t{ extern unsigned int g0245d_exp; g0245d_exp = 4u; }\n"
       "\tvm_pageout();\n\t/*NOTREACHED*/\n}\n")
s = s.replace(old, new, 1)
open(ST, "w", encoding="utf-8").write(s)
print("PATCH1115 DONE")
