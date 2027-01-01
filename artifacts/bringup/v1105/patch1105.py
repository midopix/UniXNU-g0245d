# -*- coding: utf-8 -*-
# v1105: breadcrumbs for the L32->L39 window (v1102 wedged with es=32, ev=0).
#  - bsd_init.c: plain exec_stage stores 33..37 between step(32) and step(39)
#  - arm_init.c: g0245d_zone + g0245d_zone_set (PID1-thread filtered):
#      101 step entry, 102..106 phase zones, 107 step exit,
#      108 trace entry, 109 trace exit
#  - report line gains "zo" after "mo"
ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
BSD = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/bsd/kern/bsd_init.c"

src = open(ARM, "r", encoding="utf-8").read()
assert "g0245d_zone" not in src, "zone name already in use"

# (a) global + helper, anchored right after the g0245d_it definition
old = "void         *g0245d_it;       /* PID1's thread, captured in bsd_utaskbootstrap */\n"
assert src.count(old) == 1, "g0245d_it anchor=%d" % src.count(old)
new = old + ("\n/* g0245d v1105: breadcrumb zone for the L32 window.  Only PID1's own\n"
             " * writes count, so timer/scheduler probes from other threads cannot\n"
             " * mask the wedged statement. */\n"
             "unsigned int g0245d_zone;      /* 0 = untouched; see v1105 zone table */\n"
             "void\ng0245d_zone_set(unsigned int z)\n{\n"
             "\tif (g0245d_it == 0 || (void *)current_thread() == g0245d_it) {\n"
             "\t\tg0245d_zone = z;\n\t}\n}\n")
src = src.replace(old, new, 1)

# (b) g0245d_step: 101 entry / 107 exit
old = "\tg0245d_exec_stage = n;\n\tg0245d_es_set = n;\n\tg0245d_phase(label);\n}"
assert src.count(old) == 1, "step anchor=%d" % src.count(old)
new = ("\tg0245d_exec_stage = n;\n\tg0245d_es_set = n;\n"
       "\t{ extern void g0245d_zone_set(unsigned int); g0245d_zone_set(101u); }\n"
       "\tg0245d_phase(label);\n"
       "\t{ extern void g0245d_zone_set(unsigned int); g0245d_zone_set(107u); }\n}")
src = src.replace(old, new, 1)

# (c) g0245d_phase zones 102..106  (anchor includes the signature: the row
#     preamble also appears in another paint helper at ~line 3070)
old = ("g0245d_phase(const char *label)\n{\n"
       "\tunsigned int\trow = g0245d_con_row;\n"
       "\tunsigned int\tcol = g0245d_con_col;\n"
       "\tunsigned int\ti;\n\n"
       "\tif (!g0245d_con_ready || g0245d_con_rows < 2 || label == 0) {\n\t\treturn;\n\t}\n"
       "\tg0245d_con_row = g0245d_con_rows - 1;\n\tg0245d_con_col = 0;\n"
       "\tg0245d_con_fill_row(g0245d_con_row);\n\tg0245d_con_putc('>');")
assert src.count(old) == 1, "phase head anchor=%d" % src.count(old)
new = ("g0245d_phase(const char *label)\n{\n"
       "\tunsigned int\trow = g0245d_con_row;\n"
       "\tunsigned int\tcol = g0245d_con_col;\n"
       "\tunsigned int\ti;\n\n"
       "\tif (!g0245d_con_ready || g0245d_con_rows < 2 || label == 0) {\n\t\treturn;\n\t}\n"
       "\tg0245d_con_row = g0245d_con_rows - 1;\n\tg0245d_con_col = 0;\n"
       "\tg0245d_zone_set(102u);\n"
       "\tg0245d_con_fill_row(g0245d_con_row);\n\tg0245d_con_putc('>');")
src = src.replace(old, new, 1)

old = "\tg0245d_irqrow();\n\tg0245d_v690row();\n\tg0245d_con_row = row;\n\tg0245d_con_col = col;\n\tg0245d_con_sync();\n}"
assert src.count(old) == 1, "phase tail anchor=%d" % src.count(old)
new = ("\tg0245d_zone_set(103u);\n\tg0245d_irqrow();\n"
       "\tg0245d_zone_set(104u);\n\tg0245d_v690row();\n"
       "\tg0245d_zone_set(105u);\n"
       "\tg0245d_con_row = row;\n\tg0245d_con_col = col;\n\tg0245d_con_sync();\n"
       "\tg0245d_zone_set(106u);\n}")
src = src.replace(old, new, 1)

# (d) g0245d_trace: 108 entry / 109 exit
old = ("\tg0245d_last_label = label;\n\tif (g0245d_v3_quiet(label)) {\n"
       "\t\tg0245d_trace_seq++;\n\t\tg0245d_hb();\n\t\treturn;\n\t}\n"
       "\tg0245d_con_printf(\"%u %s\\n\", ++g0245d_trace_seq, label);\n\tg0245d_hb();\n}")
assert src.count(old) == 1, "trace anchor=%d" % src.count(old)
new = ("\tg0245d_zone_set(108u);\n\tg0245d_last_label = label;\n\tif (g0245d_v3_quiet(label)) {\n"
       "\t\tg0245d_trace_seq++;\n\t\tg0245d_hb();\n\t\tg0245d_zone_set(109u);\n\t\treturn;\n\t}\n"
       "\tg0245d_con_printf(\"%u %s\\n\", ++g0245d_trace_seq, label);\n\tg0245d_hb();\n"
       "\tg0245d_zone_set(109u);\n}")
src = src.replace(old, new, 1)

# (f) report: add zo after mo
old = "\t\tp = g0245d_pin_s(p, \" mo\");\n\t\tp = g0245d_report_u(p, g0245d_mrok);\n\t}\n\t*p = 0;"
assert src.count(old) == 1, "report tail anchor=%d" % src.count(old)
new = ("\t\tp = g0245d_pin_s(p, \" mo\");\n\t\tp = g0245d_report_u(p, g0245d_mrok);\n"
       "\t\t{ extern unsigned int g0245d_zone;\n"
       "\t\tp = g0245d_pin_s(p, \" zo\");\n"
       "\t\tp = g0245d_report_u(p, g0245d_zone & 0xffffu); }\n\t}\n\t*p = 0;")
src = src.replace(old, new, 1)
open(ARM, "w", encoding="utf-8").write(src)

# ---- bsd_init.c: exec_stage breadcrumbs 33..37 ----
bsrc = open(BSD, "r", encoding="utf-8").read()

old = "\t  g0245d_step(32, \"L32 ufs probe\"); }\n"
assert bsrc.count(old) == 1, "L32 anchor=%d" % bsrc.count(old)
new = old + "\t{ extern unsigned int g0245d_exec_stage; g0245d_exec_stage = 33u; }   /* v1105 */\n"
bsrc = bsrc.replace(old, new, 1)

for ck, code in [(157, 34), (140, 35), (120, 36)]:
    old = "\t  if (%du > g0245d_ckpt) { g0245d_ckpt = %du; }\n\t  g0245d_ktok(%du); }\n" % (ck, ck, ck)
    assert bsrc.count(old) == 1, "ktok %d anchor=%d" % (ck, bsrc.count(old))
    new = old + "\t{ extern unsigned int g0245d_exec_stage; g0245d_exec_stage = %du; }   /* v1105 */\n" % code
    bsrc = bsrc.replace(old, new, 1)

old = "\t{ extern void g0245d_trace(const char *); g0245d_trace(\"v320 lip call\"); }\n"
assert bsrc.count(old) == 1, "lip-call anchor=%d" % bsrc.count(old)
new = old + "\t{ extern unsigned int g0245d_exec_stage; g0245d_exec_stage = 37u; }   /* v1105 */\n"
bsrc = bsrc.replace(old, new, 1)

open(BSD, "w", encoding="utf-8").write(bsrc)
print("PATCH1105 DONE")
