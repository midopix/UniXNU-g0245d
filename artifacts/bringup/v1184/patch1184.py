import sys
base = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = base + "/osfmk/arm/arm_init.c"
EXC = base + "/osfmk/kern/exception.c"

arm = open(ARM).read()
if "g0245d_rec_excpc" not in arm:
    OLD = "unsigned int g0245d_exc[32], g0245d_exc_n;"
    assert arm.count(OLD) == 1, ("arm anchor", arm.count(OLD))
    NEW = (OLD + "\n"
           "unsigned long long g0245d_exc_pc4[4], g0245d_exc_lr4[4]; /* v1184 */\n"
           "void\n"
           "g0245d_rec_excpc(void *thp, unsigned int idx)\n"
           "{\n"
           "\tthread_t th = (thread_t)thp;\n"
           "\tarm_saved_state_t *ss = th->machine.upcb;\n"
           "\tif (ss != (arm_saved_state_t *)0) {\n"
           "\t\tg0245d_exc_pc4[idx & 3u] = (unsigned long long)get_saved_state_pc(ss);\n"
           "\t\tg0245d_exc_lr4[idx & 3u] = (unsigned long long)get_saved_state_lr(ss);\n"
           "\t}\n"
           "}")
    arm = arm.replace(OLD, NEW, 1)
    open(ARM, "w").write(arm)
    print("ARM: v1184 exc pc/lr helper ok")
else:
    print("ARM: skip")

exc = open(EXC).read()
if "g0245d_rec_excpc" not in exc:
    OLD = "\t  g0245d_exc[_ei2 * 8 + 7] = codeCnt; }\n"
    assert exc.count(OLD) == 1, ("exc anchor", exc.count(OLD))
    NEW = ("\t  g0245d_exc[_ei2 * 8 + 7] = codeCnt;\n"
           "\t  { extern void g0245d_rec_excpc(void *, unsigned int);\n"
           "\t    g0245d_rec_excpc((void *)thread, _ei2); } }\n")
    exc = exc.replace(OLD, NEW, 1)
    open(EXC, "w").write(exc)
    print("EXC: v1184 exc pc/lr record ok")
else:
    print("EXC: skip")
print("v1184 patch done")
