# -*- coding: utf-8 -*-
# v1159: close-vault. When PID1 opens the dyld cache dir (env override), remember the
# fd in g0245d_vault[1]; sys close_nocancel on that fd is faked-success (returns 0
# without closing) so dyld's cacheDirFD survives ignite()'s fd cleanup.
# vault[0]=want [1]=cachedir fd [2]=vault hits [3]=open err [4]=open ok n
# vault[5]=last blocked fd [6]=path seen n
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = T + "/osfmk/arm/arm_init.c"
SC = T + "/bsd/dev/arm/systemcalls.c"
KD = T + "/bsd/kern/kern_descrip.c"

s = open(ARM, "r", encoding="utf-8").read()
if "g0245d_vault" not in s:
    anc = "int g0245d_sigfc[4];"
    assert s.count(anc) == 1
    s = s.replace(anc, anc + "\nint g0245d_vault[8]; /* v1159: close-vault for dyld cacheDirFD */")
    open(ARM, "w", encoding="utf-8").write(s)
print("arm ok")

c = open(SC, "r", encoding="utf-8").read()
if "g0245d_vault" not in c:
    # 1) mark want when the cache dir open is seen
    old1 = "\tg0245d_op_path[idx][63] = 0;\n\tg0245d_op_n++;"
    new1 = ("\tg0245d_op_path[idx][63] = 0;\n"
            "\tif (code == 5u || code == 277u || code == 398u) {\n"
            "\t\tstatic const char want[] = \"/private/preboot/System/Library/Caches/com.apple.dyld\";\n"
            "\t\tint i2 = 0, ok = 0;\n"
            "\t\tif (g0245d_op_path[idx][0] == '/') {\n"
            "\t\t\tok = 1;\n"
            "\t\t\tfor (i2 = 0; i2 < 60; i2++) {\n"
            "\t\t\t\tif (want[i2] == 0) break;\n"
            "\t\t\t\tif (g0245d_op_path[idx][i2] != want[i2]) { ok = 0; break; }\n"
            "\t\t\t}\n"
            "\t\t}\n"
            "\t\tif (ok) { extern int g0245d_vault[8]; g0245d_vault[0] = 1; g0245d_vault[6]++; }\n"
            "\t}\n"
            "\tg0245d_op_n++;")
    assert c.count(old1) == 1, ("sc1", c.count(old1))
    c = c.replace(old1, new1)
    # 2) after sy_call: capture the returned fd / error
    old2 = "\t  } }\n\tAUDIT_SYSCALL_EXIT(code, proc, uthread, error);"
    new2 = ("\t  } }\n"
            "\t{ extern int g0245d_vault[8];\n"
            "\t  if (proc->p_pid <= 1 && (code == 5u || code == 277u || code == 398u) && g0245d_vault[0] == 1) {\n"
            "\t\tg0245d_vault[0] = 0;\n"
            "\t\tif (error) { g0245d_vault[3] = error; }\n"
            "\t\telse { g0245d_vault[1] = (int)uthread->uu_rval[0]; g0245d_vault[4]++; }\n"
            "\t  } }\n"
            "\tAUDIT_SYSCALL_EXIT(code, proc, uthread, error);")
    assert c.count(old2) == 1, ("sc2", c.count(old2))
    c = c.replace(old2, new2)
    open(SC, "w", encoding="utf-8").write(c)
print("sc ok")

k = open(KD, "r", encoding="utf-8").read()
if "g0245d_vault" not in k:
    oldk = "close_nocancel(proc_t p, int fd)\n{\n\tstruct fileproc *fp;\n"
    newk = (oldk +
            "\n\t{ extern int g0245d_vault[8];\n"
            "\t  if (p != NULL && p->p_pid <= 1 && g0245d_vault[4] > 0 &&\n"
            "\t      fd == g0245d_vault[1]) {\n"
            "\t\tg0245d_vault[2]++;\n"
            "\t\tg0245d_vault[5] = fd;\n"
            "\t\treturn 0; /* v1159: keep dyld cacheDirFD alive */\n"
            "\t  } }\n")
    assert k.count(oldk) == 1, ("kd", k.count(oldk))
    k = k.replace(oldk, newk)
    open(KD, "w", encoding="utf-8").write(k)
print("kd ok")
print("PATCH1159 DONE")
