# -*- coding: utf-8 -*-
# v1168: PID1 syscall census to see whether launchd keeps running after the
# shared region map succeeded (kr=0 in v1167).
# g0245d_p1[8]: [0]=total PID1 syscalls  [1]=syscalls after map2  [2]=map2-seen
#   [3]=ring idx  [4]=map2 kr  [5]=map2 calls
# g0245d_p1n[16]: ring of last PID1 syscall numbers
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = T + "/osfmk/arm/arm_init.c"
SC = T + "/bsd/dev/arm/systemcalls.c"
VU = T + "/bsd/vm/vm_unix.c"

a = open(ARM, "r", encoding="utf-8").read()
if "g0245d_p1" not in a:
    old = "int g0245d_srg[8];"
    assert a.count(old) == 1, ("arm", a.count(old))
    a = a.replace(old, old + "\nint g0245d_p1[8];\nint g0245d_p1n[16];")
    open(ARM, "w", encoding="utf-8").write(a)
    print("ARM: g0245d_p1/p1n declared")
else:
    print("ARM: g0245d_p1 present")

s = open(SC, "r", encoding="utf-8").read()
if "g0245d_p1n[g0245d_p1[3] & 15]" in s:
    print("SC: already patched (v1168), skip")
else:
    old = ("\t\t    (unsigned long long)uthread->uu_arg[5]);\n"
           "\t}\n"
           "\tuthread->uu_flag |= UT_NOTCANCELPT;\n")
    assert s.count(old) == 1, ("sc", s.count(old))
    new = ("\t\t    (unsigned long long)uthread->uu_arg[5]);\n"
           "\t}\n"
           "\t/* g0245d v1168: PID1 syscall census */\n"
           "\tif (proc->p_pid <= 1) {\n"
           "\t\textern int g0245d_p1[8];\n"
           "\t\textern int g0245d_p1n[16];\n"
           "\t\tg0245d_p1[0]++;\n"
           "\t\tif (g0245d_p1[2]) g0245d_p1[1]++;\n"
           "\t\tg0245d_p1n[g0245d_p1[3] & 15] = (int)code;\n"
           "\t\tg0245d_p1[3]++;\n"
           "\t}\n"
           "\tuthread->uu_flag |= UT_NOTCANCELPT;\n")
    s = s.replace(old, new)
    open(SC, "w", encoding="utf-8").write(s)
    print("SC: applied v1168 PID1 census")

u = open(VU, "r", encoding="utf-8").read()
if "g0245d_p1[2] = 1" in u:
    print("VU: already patched (v1168), skip")
else:
    old = ("\t{ extern int g0245d_sr[8]; g0245d_sr[3] = (int)kr;\n"
           "\t  g0245d_sr[4] = (int)slide_amount; g0245d_sr[7] = 5; }\n"
           "done:\n")
    assert u.count(old) == 1, ("vu", u.count(old))
    new = ("\t{ extern int g0245d_sr[8]; g0245d_sr[3] = (int)kr;\n"
           "\t  g0245d_sr[4] = (int)slide_amount; g0245d_sr[7] = 5; }\n"
           "done:\n"
           "\t{ extern int g0245d_p1[8]; g0245d_p1[2] = 1;\n"
           "\t  g0245d_p1[4] = (int)kr; g0245d_p1[5]++; }\n")
    u = u.replace(old, new)
    open(VU, "w", encoding="utf-8").write(u)
    print("VU: applied v1168 map2 marker")
print("PATCH1168 DONE")
