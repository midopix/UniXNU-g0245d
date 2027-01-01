# -*- coding: utf-8 -*-
# v1112: v1111 A/B: ex=1 (thread_suspend(pid1) OK) but the machine STILL froze
# at sz=231 -> the kill is NOT PID1's first dispatch.  Re-reading the whole
# chain: every freeze (202/212/228/231) is the same call chain
# trace -> hb -> report, with the last surviving lane-write being whatever
# probe existed upstream of g0245d_report()'s buffer building.  13,830 earlier
# traces (other contexts) painted fine; the startup thread's context dies.
# Lead theory: report's STACK-resident `char buf[96]` write data-aborts
# (SP region not writable at this depth), the exception entry then pushes the
# trap frame onto the same bad stack -> nested abort cascade -> dead machine,
# no panic print, t= frozen.  v1112 A/B test:
#   1) buf becomes `static char buf[96]` (bss) - if machine lives, confirmed.
#   2) hb captures SP at entry and prints " sp=xxxxxxxx" on the hb row, so we
#      see the failing SP even when report dies right after.
#   3) report gets a 236 probe after the first (static) buffer write.
ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
a = open(ARM, "r", encoding="utf-8").read()
assert "v1112" not in a
rep_head = "g0245d_report(void)\n{\n\tchar buf[96];\n"
assert a.count(rep_head) == 1, "report head=%d" % a.count(rep_head)

# global
old = "unsigned int g0245d_exp;        /* v1111: thread_suspend(pid1) result */\n"
assert a.count(old) == 1
a = a.replace(old, "unsigned long g0245d_spv;       /* v1112: SP sampled at hb entry */\n" + old, 1)

# 1) static buf (report's own declaration only)
a = a.replace(rep_head, "\tg0245d_report(void)\n{\n\tstatic char buf[96];   /* v1112: keep off the stack */\n", 1)

# 2) hb: sample SP right after the guards (next to smark 220)
old = "\t{ extern void g0245d_smark(unsigned int, unsigned int); g0245d_smark(0u, 220u); }\n"
assert a.count(old) == 1, "hb 220=%d" % a.count(old)
a = a.replace(old, old + "\t{ extern unsigned long g0245d_spv; __asm__ volatile (\"mov %0, sp\" : \"=r\" (g0245d_spv)); }\n", 1)

# 3) hb: print sp= after the t= stamp, before the st= block
old = ("\t\tg0245d_con_puts(\" t=\");\n"
       "\t\tg0245d_con_putu((unsigned long)(v637_ct & 0xffffffull), 16, 6);\n"
       "\t}\n")
assert a.count(old) == 1, "t block=%d" % a.count(old)
new = (old[:-3] +
       "\t{ extern unsigned long g0245d_spv;\n"
       "\t\tg0245d_con_puts(\" sp=\");\n"
       "\t\tg0245d_con_putu((unsigned long)(g0245d_spv & 0xffffffffull), 16, 8); }\n"
       "\t}\n")
a = a.replace(old, new, 1)

# 4) report: 236 after the first static-buf write
old = '\tp = buf;\n\tp = g0245d_pin_s(p, "a");\n'
assert a.count(old) == 1, "a-field=%d" % a.count(old)
a = a.replace(old, old + "\t{ extern void g0245d_smark(unsigned int, unsigned int); g0245d_smark(0u, 236u); }\n", 1)

open(ARM, "w", encoding="utf-8").write(a)
print("PATCH1112 DONE")
