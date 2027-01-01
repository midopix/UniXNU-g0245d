# -*- coding: utf-8 -*-
# v1109: v1108 readout (VID_20261229_144932): sz=212 (all frames), sl66 kl111 es=92
#   sz=212 is written right before v3_quiet()'s final return; the quiet branch
#   then does trace_seq++ -> g0245d_hb() -> smark(206) ... 206 never fired,
#   and neither did 208/203 -> the startup thread wedged INSIDE g0245d_hb().
# v1109 puts startup-lane breadcrumbs (220..229) through hb()'s body so the
# exact statement is named next boot.
ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
a = open(ARM, "r", encoding="utf-8").read()
assert "g0245d_smark(0u, 220u)" not in a

def mark(code, indent="\t"):
    return '%s{ extern void g0245d_smark(unsigned int, unsigned int); g0245d_smark(0u, %du); }\n' % (indent, code)

# 220: past the console guards, before fill_row
old = "\tif (!g0245d_con_ready || g0245d_con_rows < 5) {\n\t\treturn;\n\t}\n\tg0245d_con_row = g0245d_con_rows - 4;\n"
assert a.count(old) == 1, "220=%d" % a.count(old)
a = a.replace(old, old.replace("\tg0245d_con_row = g0245d_con_rows - 4;\n", mark(220) + "\tg0245d_con_row = g0245d_con_rows - 4;\n"), 1)

# 221: after fill_row, before the "hb307 v637" puts
old = '\tg0245d_con_fill_row(g0245d_con_row);\n\tg0245d_con_puts("hb307 v637 ");'
assert a.count(old) == 1, "221=%d" % a.count(old)
a = a.replace(old, '\tg0245d_con_fill_row(g0245d_con_row);\n' + mark(221) + '\tg0245d_con_puts("hb307 v637 ");', 1)

# 222: after the u=/el=/sc=/es= block
old = "\t  g0245d_con_putu((unsigned long)g0245d_exec_stage, 10, 0); }\n\t{ extern unsigned long g0245d_execve_n;\n"
assert a.count(old) == 1, "222=%d" % a.count(old)
a = a.replace(old, "\t  g0245d_con_putu((unsigned long)g0245d_exec_stage, 10, 0); }\n" + mark(222) + "\t{ extern unsigned long g0245d_execve_n;\n", 1)

# 223: after the ev=/erc=/bt= block
old = "\t  g0245d_con_putu(g0245d_btr_n, 10, 0); }\n\t/* g0245d v637: architected virtual counter"
assert a.count(old) == 1, "223=%d" % a.count(old)
a = a.replace(old, "\t  g0245d_con_putu(g0245d_btr_n, 10, 0); }\n" + mark(223) + "\t/* g0245d v637: architected virtual counter", 1)

# 224: after the t= block
old = "\t/* g0245d v648: st= counts heartbeat paints"
assert a.count(old) == 1, "224=%d" % a.count(old)
a = a.replace(old, mark(224) + old, 1)

# 225: after the st= block
old = "\t/* g0245d v642: b= is the number of refused pixels"
assert a.count(old) == 1, "225=%d" % a.count(old)
a = a.replace(old, mark(225) + old, 1)

# 226: after b=/sc= blocks, before last_label append
old = "\t/* g0245d v265: the ring can be cleared mid-wrap"
assert a.count(old) == 1, "226=%d" % a.count(old)
a = a.replace(old, mark(226) + old, 1)

# 227 before con_sync, 228 after con_sync, 229 after report
old = "\tg0245d_con_sync();\n\tg0245d_con_row = save_row;\n\tg0245d_con_col = save_col;\n\tg0245d_report();\n}\n"
assert a.count(old) == 1, "227=%d" % a.count(old)
new = (mark(227) +
       "\tg0245d_con_sync();\n" +
       mark(228) +
       "\tg0245d_con_row = save_row;\n"
       "\tg0245d_con_col = save_col;\n"
       "\tg0245d_report();\n" +
       mark(229) +
       "}\n")
a = a.replace(old, new, 1)
open(ARM, "w", encoding="utf-8").write(a)
print("PATCH1109 DONE")
