# -*- coding: utf-8 -*-
# v1156: (a) entry ring records args a1..a5 for the traced PID1 syscalls;
#        (b) return ring g0245d_r* records code/error/rval at unix_syscall_return;
#        (c) g0245d_sigfc[4]: every fcntl reaching kern_fcntl (cnt/cmd/fd).
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = T + "/osfmk/arm/arm_init.c"
SC = T + "/bsd/dev/arm/systemcalls.c"
KD = T + "/bsd/kern/kern_descrip.c"

s = open(ARM, "r", encoding="utf-8").read()
if "g0245d_op_a1" not in s:
    anc = "int g0245d_sig[8]; /* v1155: F_ADDFILESIGS probe */"
    assert s.count(anc) == 1
    s = s.replace(anc, anc + """
/* v1156: entry-ring syscall args + return ring + kern_fcntl entry */
unsigned int g0245d_op_a1[20];
unsigned int g0245d_op_a2[20];
unsigned int g0245d_op_a3[20];
unsigned int g0245d_op_a4[20];
unsigned int g0245d_op_a5[20];
unsigned int g0245d_rn;
unsigned int g0245d_rcode[24];
int g0245d_rerr[24];
long long g0245d_rval[24];
int g0245d_sigfc[4];""")
    open(ARM, "w", encoding="utf-8").write(s)
print("arm ok")

c = open(SC, "r", encoding="utf-8").read()
if "g0245d_rn" not in c:
    old = ("g0245d_open_rec(unsigned int code, unsigned long long a0, unsigned long long a1)\n{\n"
           "\textern unsigned int g0245d_op_n;\n"
           "\textern unsigned int g0245d_op_code[20];\n"
           "\textern unsigned int g0245d_op_dir[20];\n"
           "\textern char g0245d_op_path[20][64];")
    new = ("g0245d_open_rec(unsigned int code, unsigned long long a0, unsigned long long a1,\n"
           "\t    unsigned long long a2, unsigned long long a3, unsigned long long a4, unsigned long long a5)\n{\n"
           "\textern unsigned int g0245d_op_n;\n"
           "\textern unsigned int g0245d_op_code[20];\n"
           "\textern unsigned int g0245d_op_dir[20];\n"
           "\textern char g0245d_op_path[20][64];\n"
           "\textern unsigned int g0245d_op_a1[20];\n"
           "\textern unsigned int g0245d_op_a2[20];\n"
           "\textern unsigned int g0245d_op_a3[20];\n"
           "\textern unsigned int g0245d_op_a4[20];\n"
           "\textern unsigned int g0245d_op_a5[20];")
    assert c.count(old) == 1, ("sc sig", c.count(old))
    c = c.replace(old, new)
    old2 = "\tg0245d_op_dir[idx] = isat ? (unsigned int)a0 : 0xffffffffu;"
    new2 = (old2 + "\n\tg0245d_op_a1[idx] = (unsigned int)a1; g0245d_op_a2[idx] = (unsigned int)a2;\n"
            "\tg0245d_op_a3[idx] = (unsigned int)a3; g0245d_op_a4[idx] = (unsigned int)a4;\n"
            "\tg0245d_op_a5[idx] = (unsigned int)a5;")
    assert c.count(old2) == 1
    c = c.replace(old2, new2)
    old3 = ("\t\textern void g0245d_open_rec(unsigned int, unsigned long long, unsigned long long);\n"
            "\t\tg0245d_open_rec((unsigned int)code, (unsigned long long)uthread->uu_arg[0],\n"
            "\t\t    (unsigned long long)uthread->uu_arg[1]);")
    new3 = ("\t\textern void g0245d_open_rec(unsigned int, unsigned long long, unsigned long long,\n"
            "\t\t    unsigned long long, unsigned long long, unsigned long long, unsigned long long);\n"
            "\t\tg0245d_open_rec((unsigned int)code, (unsigned long long)uthread->uu_arg[0],\n"
            "\t\t    (unsigned long long)uthread->uu_arg[1], (unsigned long long)uthread->uu_arg[2],\n"
            "\t\t    (unsigned long long)uthread->uu_arg[3], (unsigned long long)uthread->uu_arg[4],\n"
            "\t\t    (unsigned long long)uthread->uu_arg[5]);")
    assert c.count(old3) == 1, ("sc call", c.count(old3))
    c = c.replace(old3, new3)
    old4 = "\tcode = uthread->syscall_code;\n\tcallp = (code >= nsysent) ? &sysent[SYS_invalid] : &sysent[code];"
    new4 = old4 + """
	{ /* g0245d v1156: PID1 selected syscall return ring */
	  extern unsigned int g0245d_rn, g0245d_rcode[24];
	  extern int g0245d_rerr[24];
	  extern long long g0245d_rval[24];
	  unsigned short rc = uthread->syscall_code;
	  if (proc != NULL && proc->p_pid <= 1 &&
	      (rc == 5u || rc == 277u || rc == 398u || rc == 463u || rc == 464u ||
	       rc == 92u || rc == 406u || rc == 153u || rc == 414u || rc == 197u ||
	       rc == 294u || rc == 536u)) {
		unsigned int ri = g0245d_rn % 24u;
		g0245d_rcode[ri] = rc;
		g0245d_rerr[ri] = error;
		g0245d_rval[ri] = (long long)uthread->uu_rval[0];
		g0245d_rn++;
	  } }"""
    assert c.count(old4) == 1, ("sc ret", c.count(old4))
    c = c.replace(old4, new4)
    open(SC, "w", encoding="utf-8").write(c)
print("sc ok")

k = open(KD, "r", encoding="utf-8").read()
if "g0245d_sigfc" not in k:
    a = "sys_fcntl_nocancel(proc_t p, struct fcntl_nocancel_args *uap, int32_t *retval)\n{"
    assert k.count(a) == 1, ("kd fcntl", k.count(a))
    k = k.replace(a, a + "\n\t{ extern int g0245d_sigfc[4]; if (p != NULL && p->p_pid <= 1) { g0245d_sigfc[0]++; g0245d_sigfc[1] = (int)uap->cmd; g0245d_sigfc[2] = (int)uap->fd; } }")
    open(KD, "w", encoding="utf-8").write(k)
print("kd ok")
print("PATCH1156 DONE")
