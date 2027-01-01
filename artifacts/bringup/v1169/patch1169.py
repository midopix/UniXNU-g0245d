# -*- coding: utf-8 -*-
# v1169: capture args+PC of high syscalls (>=530) attempted by PID1.
# v1168 showed syscall 535 (enosys in our reconstructed table) right after
# the shared-region map -> dyld/libsyscall expects a real syscall there.
# g0245d_p1a[8]: [0..5]=x0..x5  [6]=code  [7]=user PC
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = T + "/osfmk/arm/arm_init.c"
SC = T + "/bsd/dev/arm/systemcalls.c"

a = open(ARM, "r", encoding="utf-8").read()
if "int g0245d_p1a[8];" not in a:
    old = "int g0245d_p1n[16];"
    assert a.count(old) == 1, ("arm", a.count(old))
    a = a.replace(old, old + "\nint g0245d_p1a[8];")
    open(ARM, "w", encoding="utf-8").write(a)
    print("ARM: g0245d_p1a declared")
else:
    print("ARM: g0245d_p1a present")

s = open(SC, "r", encoding="utf-8").read()
if "g0245d_p1a[0]" in s:
    print("SC: already patched (v1169), skip")
else:
    old = ("\t\tg0245d_p1n[g0245d_p1[3] & 15] = (int)code;\n"
           "\t\tg0245d_p1[3]++;\n"
           "\t}\n")
    assert s.count(old) == 1, ("sc", s.count(old))
    new = ("\t\tg0245d_p1n[g0245d_p1[3] & 15] = (int)code;\n"
           "\t\tg0245d_p1[3]++;\n"
           "\t}\n"
           "\tif (proc->p_pid <= 1 && code >= 530u) {\n"
           "\t\textern int g0245d_p1a[8];\n"
           "\t\tg0245d_p1a[0] = (int)get_saved_state_reg(state, 0);\n"
           "\t\tg0245d_p1a[1] = (int)get_saved_state_reg(state, 1);\n"
           "\t\tg0245d_p1a[2] = (int)get_saved_state_reg(state, 2);\n"
           "\t\tg0245d_p1a[3] = (int)get_saved_state_reg(state, 3);\n"
           "\t\tg0245d_p1a[4] = (int)get_saved_state_reg(state, 4);\n"
           "\t\tg0245d_p1a[5] = (int)get_saved_state_reg(state, 5);\n"
           "\t\tg0245d_p1a[6] = (int)code;\n"
           "\t\tg0245d_p1a[7] = (int)get_saved_state_pc(state);\n"
           "\t}\n")
    s = s.replace(old, new)
    open(SC, "w", encoding="utf-8").write(s)
    print("SC: applied v1169 high-syscall args probe")
print("PATCH1169 DONE")
