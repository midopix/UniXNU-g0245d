# -*- coding: utf-8 -*-
# v1113: v1112 readout (VID_20261229_174914): sz=236 ex=1 sl66 kl111 es=92
#   -> with buf moved off the stack, report got PAST its first buffer write
#   (236 fired, 232 never) and died at the NEXT stack-resident temp:
#   report_u()'s char t[12] (or pin_h's t[17]).  Stack-write theory holds.
#   The v1112 " sp=" landed past the 1080px edge -> invisible.
# v1113:
#   - hb row head: replace "v637 <seq>/<count>" with "sp=<8 hex>" (saves 4
#     chars, brings sp on-screen).
#   - drop the clipped sp print after t=.
#   - pin_h t[17], pin_d t[24], report_u t[12] -> static (same A/B vector;
#     if death slides past report build -> es should reach 93/94/95).
ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
a = open(ARM, "r", encoding="utf-8").read()
assert "v1113" not in a

# 1) hb head: sp instead of seq/count
old = ('\tg0245d_con_puts("hb307 v637 "); /* g0245d v637: image stamp */\n'
       '\tg0245d_con_putu((unsigned long)g0245d_trace_seq, 10, 0);\n'
       '\tg0245d_con_putc(\'/\');\n'
       '\tg0245d_con_putu((unsigned long)++g0245d_hb_count, 10, 0);\n')
assert a.count(old) == 1, "hb head=%d" % a.count(old)
new = ('\tg0245d_con_puts("hb313 sp="); /* v1113 sp replaces seq/count */\n'
       '\t{ extern unsigned long g0245d_spv;\n'
       '\t  g0245d_con_putu((unsigned long)(g0245d_spv & 0xffffffffull), 16, 8);\n'
       '\t  g0245d_con_putc(\' \'); }\n'
       '\t(void)g0245d_trace_seq; (void)g0245d_hb_count;\n')
a = a.replace(old, new, 1)

# 2) drop the v1112 sp print after t=
old = ("\t{ extern unsigned long g0245d_spv;\n"
       "\t\tg0245d_con_puts(\" sp=\");\n"
       "\t\tg0245d_con_putu((unsigned long)(g0245d_spv & 0xffffffffull), 16, 8); }\n")
assert a.count(old) == 1, "sp tail=%d" % a.count(old)
a = a.replace(old, "", 1)

# 3) static temps
for name, decl, sig in [("pin_h", "\tchar t[17];\n", "g0245d_pin_h(char *p, unsigned long long v)\n{\n"),
                        ("pin_d", "\tchar t[24];\n", "g0245d_pin_d(char *p, unsigned long long v)\n{\n"),
                        ("report_u", "\tchar t[12];\n", "g0245d_report_u(char *p, unsigned int v)\n{\n")]:
    anchor = sig + decl
    assert a.count(anchor) == 1, "%s decl=%d" % (name, a.count(anchor))
    a = a.replace(anchor, sig + "\tstatic " + decl.strip() + "   /* v1113: off the stack */\n", 1)

open(ARM, "w", encoding="utf-8").write(a)
print("PATCH1113 DONE")
