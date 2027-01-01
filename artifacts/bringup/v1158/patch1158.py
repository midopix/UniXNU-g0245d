# -*- coding: utf-8 -*-
# v1158: ring 24->32 rows, return ring 24->36, always record a0 (so close() fd and
# open() return values are visible).
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = T + "/osfmk/arm/arm_init.c"
SC = T + "/bsd/dev/arm/systemcalls.c"

s = open(ARM, "r", encoding="utf-8").read()
for a, b in [("unsigned int g0245d_op_code[24];", "unsigned int g0245d_op_code[32];"),
             ("unsigned int g0245d_op_dir[24];", "unsigned int g0245d_op_dir[32];"),
             ("unsigned int g0245d_op_a1[24];", "unsigned int g0245d_op_a1[32];"),
             ("unsigned int g0245d_op_a2[24];", "unsigned int g0245d_op_a2[32];"),
             ("unsigned int g0245d_op_a3[24];", "unsigned int g0245d_op_a3[32];"),
             ("unsigned int g0245d_op_a4[24];", "unsigned int g0245d_op_a4[32];"),
             ("unsigned int g0245d_op_a5[24];", "unsigned int g0245d_op_a5[32];"),
             ("char g0245d_op_path[24][64];", "char g0245d_op_path[32][64];"),
             ("unsigned int g0245d_rcode[24];", "unsigned int g0245d_rcode[36];"),
             ("int g0245d_rerr[24];", "int g0245d_rerr[36];"),
             ("long long g0245d_rval[24];", "long long g0245d_rval[36];")]:
    assert s.count(a) == 1, ("arm", a, s.count(a))
    s = s.replace(a, b)
open(ARM, "w", encoding="utf-8").write(s)
print("arm ok")

c = open(SC, "r", encoding="utf-8").read()
for a, b in [("extern unsigned int g0245d_op_code[24];", "extern unsigned int g0245d_op_code[32];"),
             ("extern unsigned int g0245d_op_dir[24];", "extern unsigned int g0245d_op_dir[32];"),
             ("extern char g0245d_op_path[24][64];", "extern char g0245d_op_path[32][64];"),
             ("\textern unsigned int g0245d_op_a1[24];", "\textern unsigned int g0245d_op_a1[32];"),
             ("\textern unsigned int g0245d_op_a2[24];", "\textern unsigned int g0245d_op_a2[32];"),
             ("\textern unsigned int g0245d_op_a3[24];", "\textern unsigned int g0245d_op_a3[32];"),
             ("\textern unsigned int g0245d_op_a4[24];", "\textern unsigned int g0245d_op_a4[32];"),
             ("\textern unsigned int g0245d_op_a5[24];", "\textern unsigned int g0245d_op_a5[32];"),
             ("unsigned int idx = g0245d_op_n % 24u;", "unsigned int idx = g0245d_op_n % 32u;"),
             ("\tg0245d_op_dir[idx] = isat ? (unsigned int)a0 : 0xffffffffu;", "\tg0245d_op_dir[idx] = (unsigned int)a0;"),
             ("\t  extern unsigned int g0245d_rn, g0245d_rcode[24];", "\t  extern unsigned int g0245d_rn, g0245d_rcode[36];"),
             ("\t  extern int g0245d_rerr[24];", "\t  extern int g0245d_rerr[36];"),
             ("\t  extern long long g0245d_rval[24];", "\t  extern long long g0245d_rval[36];"),
             ("\t\tunsigned int ri = g0245d_rn % 24u;", "\t\tunsigned int ri = g0245d_rn % 36u;")]:
    assert c.count(a) >= 1, ("sc", a, c.count(a))
    c = c.replace(a, b)
open(SC, "w", encoding="utf-8").write(c)
print("sc ok")
print("PATCH1158 DONE")
