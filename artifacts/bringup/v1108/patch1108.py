# -*- coding: utf-8 -*-
# v1108: v1107 readout (VID_20261229_140146): stalled state
#   a br1801 kl111 zo107 sl86? sz202 le0 lw0 lt0 ln0 ; hb es=92 frozen
# Findings:
#   - sz=202 (startup lane, written before zone_set(108)) and 203 never fired
#     -> startup thread wedged between these two smarks: the only code there is
#        g0245d_zone_set(108) / g0245d_last_label = label / g0245d_v3_quiet(label)
#   - sl=86 (not 92!) -> the 'it'-gated lane stopped accepting writes after
#     step(86 L86 bsd end); steps 87..92 ran (es=92, ktok 111..) but were
#     filtered -> g0245d_it no longer equals the startup thread.
#   - le0 lw0 lt0 ln0 and ktok(126) never seen -> pid1 (bsdinit_task) never ran.
# v1107 also livestreamed (140054): sz0/sl0 all through the mount loop, es=137.
# v1108: cut the 202->203 window finer with startup-lane codes:
#   207 after last_label store, before v3_quiet
#   209 v3_quiet entry
#   210 v3_quiet label-prefix ok
#   211 v3_quiet after seen++
#   212 v3_quiet about to return
#   208 v3_quiet returned 0 (non-quiet)
ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
a = open(ARM, "r", encoding="utf-8").read()
assert "g0245d_smark(0u, 207u)" not in a

# --- v3_quiet internals ---
old = ("static int\ng0245d_v3_quiet(const char *label)\n{\n"
       "\tif (label == 0 || label[0] != 'v' || label[1] != '3' || label[2] == '\\0') {\n"
       "\t\treturn 0;\n\t}\n"
       "\tg0245d_v3_seen++;\n"
       "\tif (g0245d_v3_seen <= 120) {\n\t\treturn 0;\n\t}\n"
       "\treturn (g0245d_v3_seen % 512ul) != 0;\n}\n")
assert a.count(old) == 1, "v3q=%d" % a.count(old)
new = ("static int\ng0245d_v3_quiet(const char *label)\n{\n"
       "\t{ extern void g0245d_smark(unsigned int, unsigned int); g0245d_smark(0u, 209u); }\n"
       "\tif (label == 0 || label[0] != 'v' || label[1] != '3' || label[2] == '\\0') {\n"
       "\t\treturn 0;\n\t}\n"
       "\t{ extern void g0245d_smark(unsigned int, unsigned int); g0245d_smark(0u, 210u); }\n"
       "\tg0245d_v3_seen++;\n"
       "\t{ extern void g0245d_smark(unsigned int, unsigned int); g0245d_smark(0u, 211u); }\n"
       "\tif (g0245d_v3_seen <= 120) {\n\t\treturn 0;\n\t}\n"
       "\t{ extern void g0245d_smark(unsigned int, unsigned int); g0245d_smark(0u, 212u); }\n"
       "\treturn (g0245d_v3_seen % 512ul) != 0;\n}\n")
a = a.replace(old, new, 1)

# --- trace: split last_label / v3_quiet ---
old = ("\tg0245d_zone_set(108u);\n"
       "\tg0245d_last_label = label;\n"
       "\tif (g0245d_v3_quiet(label)) {\n")
assert a.count(old) == 1, "trace mid=%d" % a.count(old)
new = ("\tg0245d_zone_set(108u);\n"
       "\tg0245d_last_label = label;\n"
       "\tg0245d_smark(0u, 207u);\n"
       "\tif (g0245d_v3_quiet(label)) {\n")
a = a.replace(old, new, 1)

old = ("\t\tg0245d_zone_set(109u);\n\t\treturn;\n\t}\n"
       "\tg0245d_smark(0u, 203u);\n")
assert a.count(old) == 1, "trace post-if=%d" % a.count(old)
new = ("\t\tg0245d_zone_set(109u);\n\t\treturn;\n\t}\n"
       "\tg0245d_smark(0u, 208u);\n"
       "\tg0245d_smark(0u, 203u);\n")
a = a.replace(old, new, 1)
open(ARM, "w", encoding="utf-8").write(a)
print("PATCH1108 DONE")
