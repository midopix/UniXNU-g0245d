# -*- coding: utf-8 -*-
# v1107: v1106 readout (VID_20261229_134707), boot progresses live then freezes:
#   f03: p68 r62 kl90 zo106  f05: p88 r63 n11188 br473 kl90
#   f09..f12 (t=>31s): p95 r70 n11716 br1801 kl111 zo107 es=92 le0 lw0 lt0 ln0
# -> startup thread wedged INSIDE g0245d_trace("v320 delayed free ok")
#    (es=95..98 never fired; kl stays 111).
# -> load_init_program_at_path never entered (ln=0) -> pid1 (bsdinit_task)
#    is wedged somewhere in load_init_program BEFORE the at_path call; its last
#    step exit shows as zone 107.
# v1107 adds two NON-MASKABLE breadcrumb lanes:
#   g0245d_sthr = startup thread, tagged after step(92); g0245d_szone ('sz')
#     updated only by that thread inside g0245d_trace: 200 entry / 201 rearm /
#     202 past-rearm / 203 pre-printf / 204 printf-back / 205 hb-back / 206 quiet
#   g0245d_slast ('sl') = last g0245d_step() number entered by pid1
#     (or by anyone while g0245d_it is NULL)
# Report line slimmed: a br kl zo sl sz le lw lt ln (drop p/r/n - settled).
ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
ST  = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/kern/startup.c"

# ---------- startup.c: tag the startup thread right after step(92) ----------
s = open(ST, "r", encoding="utf-8").read()
assert "g0245d_sthr" not in s
old = '\t  g0245d_step(92, "L92 tbind"); }\n'
assert s.count(old) == 1, "st92 anchor=%d" % s.count(old)
new = old + "\t{ extern void *g0245d_sthr; g0245d_sthr = (void *)current_thread(); }   /* v1107 */\n"
open(ST, "w", encoding="utf-8").write(s.replace(old, new, 1))

# ---------- arm_init.c ----------
a = open(ARM, "r", encoding="utf-8").read()
assert "g0245d_sthr" not in a

# globals after the zone decl, and the smark helper after g0245d_zone_set
old = "unsigned int g0245d_li_err, g0245d_li_w, g0245d_li_i, g0245d_li_n;   /* v1106 load_init diag */\n"
assert a.count(old) == 1, "li decl=%d" % a.count(old)
new = (old +
       "void         *g0245d_sthr;      /* v1107: startup thread, tagged after L92 */\n"
       "unsigned int g0245d_slast;      /* v1107: last step number pid1 entered */\n"
       "unsigned int g0245d_szone;      /* v1107: startup-thread breadcrumb in trace */\n")
a = a.replace(old, new, 1)

old = ("void\ng0245d_zone_set(unsigned int z)\n"
       "{\n"
       "\tif (g0245d_it == 0 || (void *)current_thread() == g0245d_it) {\n"
       "\t\tg0245d_zone = z;\n\t}\n}\n")
assert a.count(old) == 1, "zone_set=%d" % a.count(old)
new = (old +
       "\n/* v1107: n != 0 records the step number on the pid1 lane; z != 0\n"
       " * records the startup-thread lane.  Neither can be masked by other\n"
       " * threads or the timer ISR. */\n"
       "void\ng0245d_smark(unsigned int n, unsigned int z)\n"
       "{\n"
       "\tif (n != 0u && (g0245d_it == 0 || (void *)current_thread() == g0245d_it)) {\n"
       "\t\tg0245d_slast = n;\n\t}\n"
       "\tif (z != 0u && g0245d_sthr != 0 && (void *)current_thread() == g0245d_sthr) {\n"
       "\t\tg0245d_szone = z;\n\t}\n}\n")
a = a.replace(old, new, 1)

# g0245d_step: record the step number on the pid1 lane
old = "\t{ extern void g0245d_zone_set(unsigned int); g0245d_zone_set(101u); }\n"
assert a.count(old) == 1, "step 101=%d" % a.count(old)
new = old + "\t{ extern void g0245d_smark(unsigned int, unsigned int); g0245d_smark(n, 0u); }   /* v1107 */\n"
a = a.replace(old, new, 1)

# trace internals: 200..206 on the startup lane
old = ("g0245d_trace(const char *label)\n"
       "{\n"
       "\t/* g0245d v236: if something cleared the console's ready flag while\n")
assert a.count(old) == 1, "trace head=%d" % a.count(old)
new = ("g0245d_trace(const char *label)\n"
       "{\n"
       "\tg0245d_smark(0u, 200u);   /* v1107 */\n"
       "\t/* g0245d v236: if something cleared the console's ready flag while\n")
a = a.replace(old, new, 1)

old = "\tif (!g0245d_con_ready && g0245d_con_base != 0) {\n\t\tg0245d_con_ready = 1;\n"
assert a.count(old) == 1, "rearm=%d" % a.count(old)
new = ("\tif (!g0245d_con_ready && g0245d_con_base != 0) {\n"
       "\t\tg0245d_smark(0u, 201u);   /* v1107 */\n"
       "\t\tg0245d_con_ready = 1;\n")
a = a.replace(old, new, 1)

old = "\tg0245d_zone_set(108u);\n\tg0245d_last_label = label;\n"
assert a.count(old) == 1, "zone108=%d" % a.count(old)
new = "\tg0245d_smark(0u, 202u);\n" + old
a = a.replace(old, new, 1)

old = "\t\tg0245d_zone_set(109u);\n\t\treturn;\n\t}\n"
assert a.count(old) == 1, "quiet tail=%d" % a.count(old)
new = "\t\tg0245d_smark(0u, 206u);\n" + old
a = a.replace(old, new, 1)

old = ('\tg0245d_con_printf("%u %s\\n", ++g0245d_trace_seq, label);\n'
       '\tg0245d_hb();\n'
       '\tg0245d_zone_set(109u);\n'
       "}\n")
assert a.count(old) == 1, "trace tail=%d" % a.count(old)
new = ('\tg0245d_smark(0u, 203u);\n'
       '\tg0245d_con_printf("%u %s\\n", ++g0245d_trace_seq, label);\n'
       '\tg0245d_smark(0u, 204u);\n'
       '\tg0245d_hb();\n'
       '\tg0245d_smark(0u, 205u);\n'
       '\tg0245d_zone_set(109u);\n'
       "}\n")
a = a.replace(old, new, 1)

# report: drop p/r/n, add sl/sz
old = ('\tp = g0245d_pin_s(p, "a p");\n'
       '\tp = g0245d_report_u(p, g0245d_pn_n & 0xffffu);\n'
       '\tp = g0245d_pin_s(p, " r");\n'
       '\tp = g0245d_report_u(p, g0245d_rs_n & 0xffffu);\n'
       '\tp = g0245d_pin_s(p, " n");\n'
       '\tp = g0245d_report_u(p, g0245d_ring2_n & 0xfffffu);\n')
assert a.count(old) == 1, "p/r/n fields=%d" % a.count(old)
a = a.replace(old,
             '\tp = g0245d_pin_s(p, "a");\n'
             '\t(void)g0245d_pn_n; (void)g0245d_rs_n; (void)g0245d_ring2_n;\n', 1)

old = ('\t\tp = g0245d_pin_s(p, " lt");\n'
       '\t\tp = g0245d_report_u(p, g0245d_li_i & 0xffffu);\n'
       '\t\tp = g0245d_pin_s(p, " ln");\n'
       '\t\tp = g0245d_report_u(p, g0245d_li_n & 0xffffu); }\n')
assert a.count(old) == 1, "lt/ln tail=%d" % a.count(old)
new = (old +
       '\t\t{ extern unsigned int g0245d_slast, g0245d_szone;\n'
       '\t\tp = g0245d_pin_s(p, " sl");\n'
       '\t\tp = g0245d_report_u(p, g0245d_slast & 0xffffu);\n'
       '\t\tp = g0245d_pin_s(p, " sz");\n'
       '\t\tp = g0245d_report_u(p, g0245d_szone & 0xffffu); }\n')
a = a.replace(old, new, 1)
open(ARM, "w", encoding="utf-8").write(a)
print("PATCH1107 DONE")
