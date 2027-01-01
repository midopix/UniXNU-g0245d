# -*- coding: utf-8 -*-
# v1139: with the walk-loop crasher disabled, the dump completes and shows
# the CPU runs a kernel-mode thread (task 0x654ab9b0) for the whole quiet
# period -- almost certainly the idle thread; launchd's thread is stalled,
# not terminated (ttrm_n unchanged).
#  (1) re-enable both nthr reads (state/wait-event/continuation of the
#      launchd thread -> what is it blocked on);
#  (2) capture kernel_task at dump for task attribution;
#  (3) move the safe current-thread capture BEFORE the nth blocks so a
#      possible crash there cannot hide it any more.
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = T + "/osfmk/arm/arm_init.c"
def rd(p): return open(p, "r", encoding="utf-8").read()
def wr(p, s): open(p, "w", encoding="utf-8").write(s)

a = rd(ARM)

# (1) re-enable nth guards
c = a.count("if (0 && g0245d_p1_nthr64 != 0ULL &&")
assert c == 2, "disabled guards=%d" % c
a = a.replace("if (0 && g0245d_p1_nthr64 != 0ULL &&", "if (g0245d_p1_nthr64 != 0ULL &&")
print("nth guards re-enabled:", c)

# (2) kernel_task global
if "g0245d_ktask64" not in a:
    old = "\nunsigned int g0245d_run_state4[4], g0245d_run_cont4[4];\n"
    new = old + "unsigned long long g0245d_ktask64;\n"
    assert a.count(old) == 1, "ktask glob anchor=%d" % a.count(old)
    a = a.replace(old, new)
    print("ktask global added")

# (3) move the safe dump_curthr block before the nth-state block,
#     and add the kernel_task store to it.
DUMP = ("\t\t{ extern unsigned long long g0245d_dump_curthr64, g0245d_dump_curtask64;\n"
"\t\t  extern unsigned int g0245d_dump_cur_state, g0245d_dump_cur_wres,\n"
"\t\t      g0245d_dump_cur_upc, g0245d_dump_ran;\n"
"\t\t  thread_t _ct = current_thread();\n"
"\t\t  g0245d_dump_curthr64 =\n"
"\t\t      (unsigned long long)(unsigned long)(void *)_ct;\n"
"\t\t  g0245d_dump_curtask64 =\n"
"\t\t      (unsigned long long)(unsigned long)(void *)current_task();\n"
"\t\t  { extern task_t kernel_task;\n"
"\t\t    extern unsigned long long g0245d_ktask64;\n"
"\t\t    g0245d_ktask64 =\n"
"\t\t        (unsigned long long)(unsigned long)(void *)kernel_task; }\n"
"\t\t  g0245d_dump_cur_state = (unsigned int)_ct->state;\n"
"\t\t  g0245d_dump_cur_wres = (unsigned int)_ct->wait_result;\n"
"\t\t  { struct arm_saved_state *_gss3 = find_user_regs(_ct);\n"
"\t\t    g0245d_dump_cur_upc = (_gss3 != NULL) ?\n"
"\t\t        (unsigned int)(ml_get_backtrace_pc(_gss3) & 0xffffffffUL) : 0xffffffffu; }\n"
"\t\t  g0245d_dump_ran = 1u; }\n")

if "g0245d_ktask64 =" not in a:
    # extract the existing dump block (it matches DUMP minus the ktask lines)
    OLD_DUMP = DUMP.replace(
        "\t\t  { extern task_t kernel_task;\n"
        "\t\t    extern unsigned long long g0245d_ktask64;\n"
        "\t\t    g0245d_ktask64 =\n"
        "\t\t        (unsigned long long)(unsigned long)(void *)kernel_task; }\n", "")
    assert a.count(OLD_DUMP) == 1, "old dump block count=%d" % a.count(OLD_DUMP)
    # remove it from its current position
    a = a.replace(OLD_DUMP, "")
    # insert before the nth-state block
    NTH = ("\t\t  { extern unsigned long long g0245d_p1_nthr64;\n"
           "\t\t    extern unsigned int g0245d_nth_state, g0245d_nth_pri, g0245d_nth_wres,\n")
    assert a.count(NTH) == 1, "nth block anchor=%d" % a.count(NTH)
    a = a.replace(NTH, DUMP + NTH)
    wr(ARM, a); print("arm reordered")

print("PATCH1139 DONE")
