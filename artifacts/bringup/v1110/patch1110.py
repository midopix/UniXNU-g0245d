# -*- coding: utf-8 -*-
# v1110: v1109 readout (VID_20261229_145915): sl66 sz228, kl111 es=92
#   sz=228 is written right AFTER con_sync() returned inside g0245d_hb();
#   smark(229) (after g0245d_report()) never fired -> the startup thread
#   wedged inside g0245d_report().
# v1110 cuts g0245d_report() into 230..235 on the startup lane.
ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
a = open(ARM, "r", encoding="utf-8").read()
assert "g0245d_smark(0u, 230u)" not in a

def mark(code, indent="\t"):
    return '%s{ extern void g0245d_smark(unsigned int, unsigned int); g0245d_smark(0u, %du); }\n' % (indent, code)

# report: 230 after the con_ready guard
old = "\tif (!g0245d_con_ready) { return; }\n\tfor (i = 0u; i < 16u; i++) {\n"
assert a.count(old) == 1, "230=%d" % a.count(old)
a = a.replace(old, "\tif (!g0245d_con_ready) { return; }\n" + mark(230) + "\tfor (i = 0u; i < 16u; i++) {\n", 1)

# 231 after the pn loop, before p = buf
old = "\t}\n\tp = buf;\n\tp = g0245d_pin_s(p, \"a\");\n"
assert a.count(old) == 1, "231=%d" % a.count(old)
a = a.replace(old, "\t}\n" + mark(231) + "\tp = buf;\n\tp = g0245d_pin_s(p, \"a\");\n", 1)

# 232 after *p = 0, before the row22 comment
old = "\t*p = 0;\n\t/* v1097 row22:"
assert a.count(old) == 1, "232=%d" % a.count(old)
a = a.replace(old, "\t*p = 0;\n" + mark(232) + "\t/* v1097 row22:", 1)

# 233 after fill_row(22u)
old = "\t\tg0245d_con_fill_row(22u);\n\t\tfor (i2 = 0; buf[i2] != 0; i2++) {\n"
assert a.count(old) == 1, "233=%d" % a.count(old)
a = a.replace(old, "\t\tg0245d_con_fill_row(22u);\n" + mark(233, "\t\t") + "\t\tfor (i2 = 0; buf[i2] != 0; i2++) {\n", 1)

# 234 after the putc loop
old = "\t\t\tg0245d_con_putc(buf[i2]);\n\t\t}\n\t\tg0245d_con_row = srow;\n"
assert a.count(old) == 1, "234=%d" % a.count(old)
a = a.replace(old, "\t\t\tg0245d_con_putc(buf[i2]);\n\t\t}\n" + mark(234, "\t\t") + "\t\tg0245d_con_row = srow;\n", 1)

# 235 after report's con_sync
old = "\t\tg0245d_con_col = scol;\n\t\tg0245d_con_sync();\n\t}\n}\n"
assert a.count(old) == 1, "235=%d" % a.count(old)
a = a.replace(old, "\t\tg0245d_con_col = scol;\n\t\tg0245d_con_sync();\n" + mark(235, "\t\t") + "\t}\n}\n", 1)

open(ARM, "w", encoding="utf-8").write(a)
print("PATCH1110 DONE")
