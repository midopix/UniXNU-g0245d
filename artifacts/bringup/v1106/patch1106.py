# -*- coding: utf-8 -*-
# v1106: v1105 readout (VID_20261229_133302):
#   report: a p95 r70 n11716 m8 x0 br1801 kl111 me0 mo1 zo107
#   hb:     ... u=0 el=0 sc=0 es=92 ev=0 erc=-1 ...
#   es=92 = startup.c step(92 "L92 tbind"); kl=111 = ktok(111) right before it.
#   -> bsd_init returned; the startup thread wedged before ktok(112), i.e. inside
#   g0245d_trace("v320 delayed free ok") or vm_free_delayed_pages(); vm_pageout
#   (L94) never starts.  ev=0: execve never returned and never ran -> every
#   load_init_program_at_path() try bailed out before the execve() call.
# Patch:
#  A) startup.c: es=95 after the delayed-free trace
#  B) vm_resident.c: es 96/97/98/145/146 inside vm_free_delayed_pages()
#  C) kern_exec.c: li_w 48..53 inside load_init_program_at_path; li_i/li_err
#     stored after each loop try
#  D) arm_init.c: globals + report fields le/lw/lt/ln (drop m/x/me/mo)
ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
KE  = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/bsd/kern/kern_exec.c"
ST  = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/kern/startup.c"
VR  = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/vm/vm_resident.c"

# ---------- A) startup.c ----------
s = open(ST, "r", encoding="utf-8").read()
assert "g0245d_exec_stage = 95u" not in s
old = '\t{ extern void g0245d_trace(const char *); g0245d_trace("v320 delayed free ok"); }\n'
assert s.count(old) == 1, "st anchor=%d" % s.count(old)
new = old + '\t{ extern unsigned int g0245d_exec_stage; g0245d_exec_stage = 95u; }   /* v1106 */\n'
open(ST, "w", encoding="utf-8").write(s.replace(old, new, 1))
# ---------- B) vm_resident.c ----------
v = open(VR, "r", encoding="utf-8").read()
assert "g0245d_exec_stage = 96u" not in v
S = '\t{ extern unsigned int g0245d_exec_stage; g0245d_exec_stage = %du; }   /* v1106 */\n'
old = "void\nvm_free_delayed_pages(void)\n{\n\tvm_page_t   p;\n"
assert v.count(old) == 1, "vr head=%d" % v.count(old)
new = "void\nvm_free_delayed_pages(void)\n{\n" + (S % 96) + "\tvm_page_t   p;\n"
v = v.replace(old, new, 1)

old = "\t/*\n\t * Free the pages in reverse order if not himemory mode.\n"
assert v.count(old) == 1, "vr loop2=%d" % v.count(old)
v = v.replace(old, (S % 97) + old, 1)

old = "\t/*\n\t * Free up any unused full pages at the end of the vm_pages[] array\n"
assert v.count(old) == 1, "vr unused=%d" % v.count(old)
v = v.replace(old, (S % 98) + old, 1)

old = "\t/*\n\t * now we can create the VM page array zone\n\t */\n\tvm_page_module_init_delayed();\n"
assert v.count(old) == 1, "vr zone=%d" % v.count(old)
new = (S % 145) + old + (S % 146)
v = v.replace(old, new, 1)
open(VR, "w", encoding="utf-8").write(v)

# ---------- C) kern_exec.c ----------
k = open(KE, "r", encoding="utf-8").read()
assert "g0245d_li_w" not in k
old = "load_init_program_at_path(proc_t p, user_addr_t scratch_addr, const char* path, user_addr_t envp)\n{\n"
assert k.count(old) == 1, "kip head=%d" % k.count(old)
new = (old +
       "\t{ extern unsigned int g0245d_li_w, g0245d_li_n;\n"
       "\t  g0245d_li_n++;\n\t  g0245d_li_w = 48u; }   /* v1106 */\n")
k = k.replace(old, new, 1)

for sn, code, tag in [(49, 49, "path"), (50, 50, "argv"), (51, 51, "sst"), (52, 52, "execve")]:
    old = '\t  g0245d_step(%d, "L%d %s"); }\n' % (sn, sn, tag)
    assert k.count(old) == 1, "step%d anchor=%d" % (sn, k.count(old))
    new = old + ('\t{ extern unsigned int g0245d_li_w; g0245d_li_w = %du; }   /* v1106 */\n' % code)
    k = k.replace(old, new, 1)

old = "\t  g0245d_execve_n++;\n\t  g0245d_execve_rc = (long)error; }\n"
assert k.count(old) == 1, "ev anchor=%d" % k.count(old)
new = old + "\t{ extern unsigned int g0245d_li_w; g0245d_li_w = 53u; }   /* v1106 */\n"
k = k.replace(old, new, 1)

old = "\t\t  g0245d_phase(v359tbuf); }\n"
assert k.count(old) == 1, "v359 anchor=%d" % k.count(old)
new = (old +
       "\t\t{ extern unsigned int g0245d_li_i, g0245d_li_err;\n"
       "\t\t  g0245d_li_i = (unsigned int)i;\n\t\t  g0245d_li_err = (unsigned int)error; }   /* v1106 */\n")
k = k.replace(old, new, 1)
open(KE, "w", encoding="utf-8").write(k)

# ---------- D) arm_init.c ----------
a = open(ARM, "r", encoding="utf-8").read()
old = "unsigned int g0245d_zone;      /* 0 = untouched; see v1105 zone table */\n"
assert a.count(old) == 1, "zone decl=%d" % a.count(old)
new = old + "unsigned int g0245d_li_err, g0245d_li_w, g0245d_li_i, g0245d_li_n;   /* v1106 load_init diag */\n"
a = a.replace(old, new, 1)

# drop m / x fields (keep the variables used via (void) cast)
old = ('\tp = g0245d_pin_s(p, " m");\n'
       '\tp = g0245d_report_u(p, bcode);\n'
       '\tp = g0245d_pin_s(p, " x");\n'
       '\tp = g0245d_report_u(p, g0245d_nxsb);\n')
assert a.count(old) == 1, "m/x fields=%d" % a.count(old)
a = a.replace(old, "\t(void)gcode; (void)fcode; (void)bcode; (void)g0245d_nxsb;\n", 1)

# drop me / mo fields
old = ('\t\tp = g0245d_pin_s(p, " me");\n'
       '\t\tp = g0245d_report_u(p, g0245d_mrerr);\n'
       '\t\tp = g0245d_pin_s(p, " mo");\n'
       '\t\tp = g0245d_report_u(p, g0245d_mrok);\n')
assert a.count(old) == 1, "me/mo fields=%d" % a.count(old)
a = a.replace(old, "\t\t(void)g0245d_mrerr; (void)g0245d_mrok;\n", 1)

# add le/lw/lt/ln after zo block
old = ('\t\t{ extern unsigned int g0245d_zone;\n'
       '\t\tp = g0245d_pin_s(p, " zo");\n'
       '\t\tp = g0245d_report_u(p, g0245d_zone & 0xffffu); }\n')
assert a.count(old) == 1, "zo block=%d" % a.count(old)
new = (old +
       '\t\t{ extern unsigned int g0245d_li_err, g0245d_li_w, g0245d_li_i, g0245d_li_n;\n'
       '\t\tp = g0245d_pin_s(p, " le");\n'
       '\t\tp = g0245d_report_u(p, g0245d_li_err & 0xffffu);\n'
       '\t\tp = g0245d_pin_s(p, " lw");\n'
       '\t\tp = g0245d_report_u(p, g0245d_li_w & 0xffffu);\n'
       '\t\tp = g0245d_pin_s(p, " lt");\n'
       '\t\tp = g0245d_report_u(p, g0245d_li_i & 0xffffu);\n'
       '\t\tp = g0245d_pin_s(p, " ln");\n'
       '\t\tp = g0245d_report_u(p, g0245d_li_n & 0xffffu); }\n')
a = a.replace(old, new, 1)
open(ARM, "w", encoding="utf-8").write(a)
print("PATCH1106 DONE")
