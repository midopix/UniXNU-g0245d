# -*- coding: utf-8 -*-
# v1157: (a) return ring moved right after sy_call (arm64 real return path);
#        (b) trace fstat64(339)/close(6)/close_nocancel(399)/sr_check(294)/sr_map2(536)
#        entries too; (c) ring 20 -> 24 rows (path 64B kept).
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = T + "/osfmk/arm/arm_init.c"
SC = T + "/bd/dev/arm/systemcalls.c".replace("/bd/", "/bsd/")

s = open(ARM, "r", encoding="utf-8").read()
for a, b in [("unsigned int g0245d_op_code[20];", "unsigned int g0245d_op_code[24];"),
             ("unsigned int g0245d_op_dir[20];", "unsigned int g0245d_op_dir[24];"),
             ("unsigned int g0245d_op_a1[20];", "unsigned int g0245d_op_a1[24];"),
             ("unsigned int g0245d_op_a2[20];", "unsigned int g0245d_op_a2[24];"),
             ("unsigned int g0245d_op_a3[20];", "unsigned int g0245d_op_a3[24];"),
             ("unsigned int g0245d_op_a4[20];", "unsigned int g0245d_op_a4[24];"),
             ("unsigned int g0245d_op_a5[20];", "unsigned int g0245d_op_a5[24];"),
             ("char g0245d_op_path[20][64];", "char g0245d_op_path[24][64];")]:
    assert s.count(a) == 1, ("arm", a, s.count(a))
    s = s.replace(a, b)
open(ARM, "w", encoding="utf-8").write(s)
print("arm ok")

c = open(SC, "r", encoding="utf-8").read()
old = ("\textern unsigned int g0245d_op_code[20];\n\textern unsigned int g0245d_op_dir[20];\n\textern char g0245d_op_path[20][64];\n"
       "\textern unsigned int g0245d_op_a1[20];\n\textern unsigned int g0245d_op_a2[20];\n"
       "\textern unsigned int g0245d_op_a3[20];\n\textern unsigned int g0245d_op_a4[20];\n"
       "\textern unsigned int g0245d_op_a5[20];")
new = old.replace("[20]", "[24]")
assert c.count(old) == 1, ("sc decl", c.count(old))
c = c.replace(old, new)
old2 = "\tunsigned int idx = g0245d_op_n % 20u;"
new2 = "\tunsigned int idx = g0245d_op_n % 24u;"
assert c.count(old2) == 1
c = c.replace(old2, new2)
old3 = ("\tif (proc->p_pid <= 1 && (code == 5u || code == 277u || code == 398u ||\n"
        "\t    code == 463u || code == 464u || code == 92u || code == 406u ||\n"
        "\t    code == 153u || code == 414u || code == 197u)) {")
new3 = ("\tif (proc->p_pid <= 1 && (code == 5u || code == 277u || code == 398u ||\n"
        "\t    code == 463u || code == 464u || code == 92u || code == 406u ||\n"
        "\t    code == 153u || code == 414u || code == 197u || code == 339u ||\n"
        "\t    code == 6u || code == 399u || code == 294u || code == 536u)) {")
assert c.count(old3) == 1, ("sc cond", c.count(old3))
c = c.replace(old3, new3)
old4 = "\tint haspath = (code == 5u || code == 277u || code == 398u || code == 463u || code == 464u);"
assert c.count(old4) == 1
# leave haspath as is (only open family carries a path)
old5 = ("\terror = (*(callp->sy_call))(proc, &uthread->uu_arg[0], &(uthread->uu_rval[0]));\n"
        "\tAUDIT_SYSCALL_EXIT(code, proc, uthread, error);")
new5 = ("\terror = (*(callp->sy_call))(proc, &uthread->uu_arg[0], &(uthread->uu_rval[0]));\n"
        "\t{ /* g0245d v1157: PID1 selected syscall return ring (arm64 path) */\n"
        "\t  extern unsigned int g0245d_rn, g0245d_rcode[24];\n"
        "\t  extern int g0245d_rerr[24];\n"
        "\t  extern long long g0245d_rval[24];\n"
        "\t  if (proc->p_pid <= 1 && (code == 5u || code == 277u || code == 398u ||\n"
        "\t      code == 463u || code == 464u || code == 92u || code == 406u ||\n"
        "\t      code == 153u || code == 414u || code == 197u || code == 339u ||\n"
        "\t      code == 6u || code == 399u || code == 294u || code == 536u)) {\n"
        "\t\tunsigned int ri = g0245d_rn % 24u;\n"
        "\t\tg0245d_rcode[ri] = code;\n"
        "\t\tg0245d_rerr[ri] = error;\n"
        "\t\tg0245d_rval[ri] = (long long)uthread->uu_rval[0];\n"
        "\t\tg0245d_rn++;\n"
        "\t  } }\n"
        "\tAUDIT_SYSCALL_EXIT(code, proc, uthread, error);")
assert c.count(old5) == 1, ("sc ret", c.count(old5))
c = c.replace(old5, new5)
open(SC, "w", encoding="utf-8").write(c)
print("sc ok")
print("PATCH1157 DONE")
